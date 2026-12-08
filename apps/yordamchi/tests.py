"""AI yordamchi testlari. Claude API hech qachon chaqirilmaydi — javoblar mock qilinadi."""
import json
from decimal import Decimal
from io import StringIO
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import anthropic
import httpx2
from django.core.management import call_command
from django.test import override_settings

from apps.accounts.telegram import WEBHOOK_YOLI, buyruqlar_menyusini_ornat, webhook_maxfiy_kalit, yordam_matni
from apps.arizalar.models import Ariza, Sharh
from apps.core.testing import BaseAPITestCase, ariza_yarat, usta_yarat
from apps.ustalar.models import Xizmat

from . import services
from .asboblar import bajar
from .models import SuhbatXabari

CHAT = 777
USTA_TELEFONI = '+998900000001'


def matn_javob(matn):
    return SimpleNamespace(stop_reason='end_turn', content=[SimpleNamespace(type='text', text=matn)])


def asbob_javob(nom, kirish, blok_id='toolu_1'):
    return SimpleNamespace(
        stop_reason='tool_use',
        content=[SimpleNamespace(type='tool_use', id=blok_id, name=nom, input=kirish)],
    )


def asbob_natijasi(create_mock, chaqiruv=1):
    """N-chi Claude chaqiruvida yuborilgan oxirgi tool_result'ni dict qilib qaytaradi."""
    xabarlar = create_mock.call_args_list[chaqiruv].kwargs['messages']
    return json.loads(xabarlar[-1]['content'][0]['content'])


@override_settings(
    ANTHROPIC_API_KEY='test-kalit', TELEGRAM_BOT_TOKEN='test-token',
    FRONTEND_URL='https://usta.test', ADMIN_TELEGRAM='usta_admin',
)
@patch('apps.accounts.telegram.bot_api')
@patch('apps.accounts.telegram.xabar_yubor')
class YordamchiTest(BaseAPITestCase):
    def setUp(self):
        super().setUp()
        self.claude = MagicMock()
        mijoz_patch = patch.object(services, 'mijoz', return_value=self.claude)
        mijoz_patch.start()
        self.addCleanup(mijoz_patch.stop)
        self.create = self.claude.messages.create
        self.usta.user.first_name, self.usta.user.last_name = 'Akmal', 'Karimov'
        self.usta.user.save()

    def webhook(self, matn, chat_id=CHAT):
        update = {'update_id': 1, 'message': {'chat': {'id': chat_id}, 'from': {'id': chat_id}, 'text': matn}}
        return self.client.post(
            WEBHOOK_YOLI, update, format='json',
            HTTP_X_TELEGRAM_BOT_API_SECRET_TOKEN=webhook_maxfiy_kalit(),
        )

    def yuborilgan(self, xabar_yubor):
        return xabar_yubor.call_args.args[1]

    # --- asosiy oqim ---

    def test_santexnik_sorasa_asbob_chaqiriladi_va_ustalar_royxati_keladi(self, xabar_yubor, bot_api):
        self.create.side_effect = [
            asbob_javob('ustalarni_qidir', {'kategoriya': 'santexnik', 'shahar': 'Toshkent'}),
            matn_javob('1. Akmal Karimov — 100 000 so\'mdan\nhttps://usta.test/ustalar/1'),
        ]
        self.assertEqual(self.webhook('Toshkentda santexnik kerak').status_code, 200)

        natija = asbob_natijasi(self.create)
        self.assertEqual(natija['kategoriya'], 'Santexnik')
        self.assertEqual(natija['jami_topildi'], 2)
        birinchi = next(u for u in natija['ustalar'] if u['id'] == self.usta.pk)
        self.assertEqual(birinchi['ism'], 'Akmal Karimov')
        self.assertEqual(birinchi['narx_dan_som'], 100000)
        self.assertEqual(birinchi['sahifa'], f'https://usta.test/ustalar/{self.usta.pk}')

        self.assertIn('Akmal Karimov', self.yuborilgan(xabar_yubor))
        bot_api.assert_any_call('sendChatAction', chat_id=CHAT, action='typing')
        self.assertEqual(SuhbatXabari.objects.filter(chat_id=CHAT).count(), 2)

    def test_asbob_natijasi_claudega_tool_result_bilan_qaytadi(self, xabar_yubor, bot_api):
        self.create.side_effect = [asbob_javob('kategoriyalar_royxati', {}), matn_javob('Santexnik, Elektrik')]
        self.webhook('qanday xizmatlar bor')
        xabarlar = self.create.call_args_list[1].kwargs['messages']
        self.assertEqual(xabarlar[-2]['role'], 'assistant')
        self.assertEqual(xabarlar[-1]['content'][0]['tool_use_id'], 'toolu_1')
        slaglar = {k['slug'] for k in asbob_natijasi(self.create)['kategoriyalar']}
        self.assertEqual(slaglar, {'santexnik', 'elektrik'})

    def test_bosh_natijada_usta_toqib_chiqarilmaydi(self, xabar_yubor, bot_api):
        self.create.side_effect = [
            asbob_javob('ustalarni_qidir', {'kategoriya': 'elektrik', 'shahar': 'Samarqand'}),
            matn_javob("Hozircha Samarqandda elektrik topilmadi."),
        ]
        self.webhook('Samarqandda elektrik bormi')
        natija = asbob_natijasi(self.create)
        self.assertEqual(natija['jami_topildi'], 0)
        self.assertEqual(natija['ustalar'], [])

    # --- maxfiylik ---

    def test_telefon_raqam_hech_qaysi_asbobdan_chiqmaydi(self, xabar_yubor, bot_api):
        self.usta.tavsif = "10 yillik tajriba. Qo'ng'iroq qiling: +998 90 123-45-67"
        self.usta.save()
        ariza = ariza_yarat(mijoz=self.mijoz, usta=self.usta, kategoriya=self.santexnik, status=Ariza.Status.BAJARILDI)
        Sharh.objects.create(ariza=ariza, baho=5, matn='Zo\'r usta, raqami 901234567')

        natijalar = json.dumps([
            bajar('ustalarni_qidir', {'kategoriya': 'santexnik'}),
            bajar('usta_haqida', {'usta_id': self.usta.pk}),
        ], ensure_ascii=False)
        for raqam in (USTA_TELEFONI, '998900000001', '900000001', '123-45-67', '901234567', 'telefon'):
            self.assertNotIn(raqam, natijalar)
        self.assertIn('[yashirilgan]', natijalar)
        self.assertNotIn(self.mijoz.first_name, natijalar)  # sharh muallifi ham oshkor bo'lmaydi

    def test_system_prompt_telefon_bermaslikni_va_usta_toqimaslikni_buyuradi(self, xabar_yubor, bot_api):
        self.create.return_value = matn_javob('Salom!')
        self.webhook('salom')
        prompt = self.create.call_args.kwargs['system']
        self.assertIn('Telefon raqam', prompt)
        self.assertIn("ustani o'ylab topma", prompt)
        self.assertIn('@usta_admin', prompt)
        self.assertNotIn('usta_top', prompt.lower())

    # --- qidiruv ---

    def test_tasdiqlanmagan_usta_va_qimmat_narx_chiqmaydi(self, xabar_yubor, bot_api):
        usta_yarat('+998900000009', shahar=self.shahar, kategoriyalar=[self.santexnik], tasdiqlangan=False)
        Xizmat.objects.filter(usta=self.begona_usta).update(narx_dan=Decimal(500000))
        natija = bajar('ustalarni_qidir', {'kategoriya': 'Santexnik', 'narx_max': 200000})
        self.assertEqual([u['id'] for u in natija['ustalar']], [self.usta.pk])

    def test_reyting_boyicha_saralanadi_va_5_tadan_oshmaydi(self, xabar_yubor, bot_api):
        for i in range(6):
            usta_yarat(f'+99890000010{i}', shahar=self.shahar, kategoriyalar=[self.santexnik])
        ariza = ariza_yarat(mijoz=self.mijoz, usta=self.begona_usta, kategoriya=self.santexnik,
                            status=Ariza.Status.BAJARILDI)
        Sharh.objects.create(ariza=ariza, baho=5, matn='Yaxshi')
        natija = bajar('ustalarni_qidir', {'kategoriya': 'santexnik'})
        self.assertEqual(natija['jami_topildi'], 8)
        self.assertEqual(len(natija['ustalar']), 5)
        self.assertEqual(natija['ustalar'][0]['id'], self.begona_usta.pk)
        self.assertEqual(natija['ustalar'][0]['reyting'], 5.0)

    def test_nomalum_kategoriya_royxat_bilan_qaytadi(self, xabar_yubor, bot_api):
        natija = bajar('ustalarni_qidir', {'kategoriya': 'kosmonavt'})
        self.assertIn('xato', natija)
        self.assertEqual(len(natija['kategoriyalar']), 2)
        self.assertIn('xato', bajar('usta_haqida', {'usta_id': 99999}))
        self.assertIn('xato', bajar('yoq_asbob', {}))
        self.assertIn('xato', bajar('ustalarni_qidir', {'notogri': 1}))

    # --- xatolar va chegaralar ---

    def test_api_xatosida_admin_haqida_xabar_beriladi(self, xabar_yubor, bot_api):
        self.create.side_effect = anthropic.APIConnectionError(request=httpx2.Request('POST', 'https://api.test'))
        self.assertEqual(self.webhook('santexnik kerak').status_code, 200)
        javob = self.yuborilgan(xabar_yubor)
        self.assertIn('hozir javob bera olmayapman', javob)
        self.assertIn('@usta_admin', javob)
        self.assertFalse(SuhbatXabari.objects.exists())

    def test_asbob_cheksiz_aylanib_qolmaydi(self, xabar_yubor, bot_api):
        self.create.return_value = asbob_javob('shaharlar_royxati', {})
        self.webhook('shaharlar')
        self.assertEqual(self.create.call_count, services.ASBOB_QADAMLARI_CHEGARASI)
        self.assertIn('hozir javob bera olmayapman', self.yuborilgan(xabar_yubor))

    @override_settings(AI_SOATLIK_CHEGARA=3)
    def test_soatlik_chegaradan_keyin_claude_chaqirilmaydi(self, xabar_yubor, bot_api):
        self.create.return_value = matn_javob('Javob')
        for _ in range(3):
            self.webhook('santexnik kerak')
        self.webhook('yana bitta')
        self.assertEqual(self.create.call_count, 3)
        self.assertIn("Juda ko'p savol", self.yuborilgan(xabar_yubor))
        # boshqa chatga ta'sir qilmaydi
        self.webhook('salom', chat_id=888)
        self.assertEqual(self.create.call_count, 4)

    def test_juda_uzun_xabar_claudega_yuborilmaydi(self, xabar_yubor, bot_api):
        self.webhook('a' * 1001)
        self.create.assert_not_called()
        self.assertIn('juda uzun', self.yuborilgan(xabar_yubor))

    def test_ai_javobidagi_html_belgilar_xavfsiz_yuboriladi(self, xabar_yubor, bot_api):
        self.create.return_value = matn_javob('Narx < 100 000 & <b>tez</b>')
        self.webhook('arzon usta')
        self.assertEqual(self.yuborilgan(xabar_yubor), 'Narx &lt; 100 000 &amp; &lt;b&gt;tez&lt;/b&gt;')

    # --- tarix ---

    def test_tarix_bazadan_olinadi_va_10_ta_xabar_bilan_cheklanadi(self, xabar_yubor, bot_api):
        self.create.return_value = matn_javob('Javob')
        for i in range(7):
            self.webhook(f'savol {i}')
        self.assertEqual(SuhbatXabari.objects.filter(chat_id=CHAT).count(), 10)

        xabarlar = self.create.call_args.kwargs['messages']
        self.assertEqual(len(xabarlar), 11)  # 10 ta tarix + yangi savol
        self.assertEqual(xabarlar[0], {'role': 'user', 'content': 'savol 1'})
        self.assertEqual(xabarlar[-1], {'role': 'user', 'content': 'savol 6'})

    def test_reset_tarixni_tozalaydi(self, xabar_yubor, bot_api):
        self.create.return_value = matn_javob('Javob')
        self.webhook('salom')
        self.webhook('/reset')
        self.assertFalse(SuhbatXabari.objects.filter(chat_id=CHAT).exists())
        self.assertIn('tozalandi', self.yuborilgan(xabar_yubor))

    def test_prompt_platforma_yollarini_havolalar_bilan_biladi(self, xabar_yubor, bot_api):
        self.create.return_value = matn_javob('...')
        self.webhook('parolni unutdim')
        prompt = self.create.call_args.kwargs['system']
        for havola in ('parol-tiklash', 'royxatdan-otish', 'usta-bolish', 'arizalarim'):
            self.assertIn(f'https://usta.test/{havola}', prompt)
        self.assertIn('/kod', prompt)
        self.assertIn('Admin tekshirgandan keyin', prompt)

    @override_settings(FRONTEND_URL='')
    def test_sayt_manzili_bolmasa_sahifa_nomi_aytiladi(self, xabar_yubor, bot_api):
        self.create.return_value = matn_javob('...')
        self.webhook('usta bolmoqchiman')
        self.assertIn("saytdagi «Usta bo'lish» sahifasi", self.create.call_args.kwargs['system'])

    # --- buyruqlar ---

    def test_yordam_buyrugi_imkoniyatlar_royxatini_beradi(self, xabar_yubor, bot_api):
        for buyruq in ('/yordam', '/help', '/nomalum'):
            self.webhook(buyruq)
            matn = self.yuborilgan(xabar_yubor)
            self.assertIn('Bot nima qila oladi', matn)
            self.assertIn('Usta topish', matn)
            self.assertIn('/kod', matn)
            self.assertIn('/reset', matn)
            self.assertIn('https://usta.test/usta-bolish', matn)
        self.create.assert_not_called()

    def test_kod_buyrugi_kontakt_tugmasini_beradi(self, xabar_yubor, bot_api):
        self.webhook('/kod')
        self.create.assert_not_called()
        self.assertTrue(xabar_yubor.call_args.args[2]['keyboard'][0][0]['request_contact'])

    def test_buyruqlar_menyusi_ai_yoqilganda_reset_bilan(self, xabar_yubor, bot_api):
        bot_api.return_value = {'ok': True}
        self.assertTrue(buyruqlar_menyusini_ornat())
        metod, = bot_api.call_args.args
        self.assertEqual(metod, 'setMyCommands')
        nomlar = [b['command'] for b in bot_api.call_args.kwargs['commands']]
        self.assertEqual(nomlar, ['start', 'kod', 'yordam', 'reset'])

    @override_settings(RENDER_EXTERNAL_HOSTNAME='usta-api.test')
    def test_server_ishga_tushganda_menyu_ham_ornatiladi(self, xabar_yubor, bot_api):
        bot_api.return_value = {'ok': True}
        call_command('set_telegram_webhook', stdout=StringIO())
        metodlar = [c.args[0] for c in bot_api.call_args_list]
        self.assertEqual(metodlar, ['setWebhook', 'setMyCommands'])

    # --- bot avvalgi funksiyalari ---

    def test_start_salomlashuv_va_kontakt_tugmasi_saqlanadi(self, xabar_yubor, bot_api):
        self.webhook('/start')
        self.create.assert_not_called()
        matn, klaviatura = xabar_yubor.call_args.args[1:3]
        self.assertIn('ustani topishga yordam', matn)
        self.assertTrue(klaviatura['keyboard'][0][0]['request_contact'])


@override_settings(ANTHROPIC_API_KEY='', TELEGRAM_BOT_TOKEN='test-token')
@patch('apps.accounts.telegram.xabar_yubor')
class AiOchiqEmasTest(BaseAPITestCase):
    def test_ai_ochiq_bolsa_menyu_va_yordamda_ai_yoq(self, xabar_yubor):
        with patch('apps.accounts.telegram.bot_api', return_value={'ok': True}) as bot_api:
            buyruqlar_menyusini_ornat()
        nomlar = [b['command'] for b in bot_api.call_args.kwargs['commands']]
        self.assertEqual(nomlar, ['start', 'kod', 'yordam'])
        self.assertNotIn('Usta topish', yordam_matni())
        self.assertNotIn('/reset', yordam_matni())

    def test_kalit_bolmasa_bot_avvalgidek_ishlaydi(self, xabar_yubor):
        update = {'update_id': 1, 'message': {'chat': {'id': CHAT}, 'from': {'id': CHAT}, 'text': 'santexnik kerak'}}
        with patch.object(services, 'mijoz') as mijoz:
            javob = self.client.post(WEBHOOK_YOLI, update, format='json',
                                     HTTP_X_TELEGRAM_BOT_API_SECRET_TOKEN=webhook_maxfiy_kalit())
        self.assertEqual(javob.status_code, 200)
        mijoz.assert_not_called()
        matn, klaviatura = xabar_yubor.call_args.args[1:3]
        self.assertIn('Raqamni yuborish', matn)
        self.assertNotIn('ustani topishga yordam', matn)
        self.assertTrue(klaviatura['keyboard'][0][0]['request_contact'])
        self.assertFalse(SuhbatXabari.objects.exists())


class AsbobAPITest(BaseAPITestCase):
    """AI asboblarining HTTP ko'rinishi (MCP server shu endpoint'lardan foydalanadi)."""

    QIDIRUV = '/api/v1/yordamchi/ustalarni-qidir/'

    def setUp(self):
        super().setUp()
        self.usta.tavsif = "Tajribali santexnik, qo'ng'iroq qiling: +998 90 123 45 67"
        self.usta.save()

    def test_qidiruv_ommaviy_va_telefonsiz(self):
        javob = self.client.get(self.QIDIRUV, {'kategoriya': 'santexnik'})
        self.assertEqual(javob.status_code, 200)
        self.assertEqual(javob.data['jami_topildi'], 2)
        self.assertNotIn('telefon', str(javob.data))
        self.assertNotIn('+99890', str(javob.data).replace(' ', ''))

    def test_qidiruv_parametrlari_tekshiriladi(self):
        notogri = ({}, {'kategoriya': 'santexnik', 'saralash': 'xato'}, {'kategoriya': 'santexnik', 'narx_max': 0})
        for parametr in notogri:
            with self.subTest(parametr=parametr):
                self.assertEqual(self.client.get(self.QIDIRUV, parametr).status_code, 400)

    def test_qidiruv_narx_va_shahar_filtri(self):
        javob = self.client.get(self.QIDIRUV, {'kategoriya': 'santexnik', 'shahar': 'Samarqand'})
        self.assertEqual(javob.data['jami_topildi'], 0)
        javob = self.client.get(self.QIDIRUV, {'kategoriya': 'santexnik', 'narx_max': 50000})
        self.assertEqual(javob.data['jami_topildi'], 0)

    def test_nomalum_kategoriya_404_va_royxat(self):
        javob = self.client.get(self.QIDIRUV, {'kategoriya': 'astronavt'})
        self.assertEqual(javob.status_code, 404)
        self.assertIn('kategoriyalar', javob.data)

    def test_usta_haqida_telefon_yashirilgan(self):
        javob = self.client.get(f'/api/v1/yordamchi/ustalar/{self.usta.pk}/')
        self.assertEqual(javob.status_code, 200)
        self.assertIn('[yashirilgan]', javob.data['tavsif'])
        self.assertNotIn(self.usta.user.telefon, str(javob.data))

    def test_tasdiqlanmagan_usta_korinmaydi(self):
        usta = usta_yarat('+998900000009', shahar=self.shahar, kategoriyalar=[self.santexnik], tasdiqlangan=False)
        self.assertEqual(self.client.get(f'/api/v1/yordamchi/ustalar/{usta.pk}/').status_code, 404)

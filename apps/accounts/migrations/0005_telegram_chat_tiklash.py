"""Bildirishnomalar qo'shilishidan oldin ro'yxatdan o'tganlarning Telegram chat'ini ulash.

0004 migratsiyasi User'ga telegram_chat_id maydonini qo'shdi, lekin uni bo'sh qoldirdi. Shuning uchun
avval botda raqamini tasdiqlagan foydalanuvchilarga (eski ustalar ham) ariza xabarlari bormasdi.

Bot faqat foydalanuvchining o'z kontaktini qabul qiladi, ya'ni TelefonTasdiq'dagi har bir yozuv —
"shu Telegram chat shu raqam egasiniki" degan Telegram tasdig'i. Har bir raqam uchun eng oxirgi chat olinadi.
"""
from django.db import migrations


def chatlarni_ula(apps, schema_editor):
    User = apps.get_model('accounts', 'User')
    TelefonTasdiq = apps.get_model('accounts', 'TelefonTasdiq')

    oxirgi_chat = {}
    for telefon, chat_id in TelefonTasdiq.objects.order_by('yaratilgan').values_list('telefon', 'chat_id'):
        oxirgi_chat[telefon] = chat_id  # keyingilari oldingisini almashtiradi: eng oxirgisi qoladi

    for user in User.objects.filter(telegram_chat_id__isnull=True, telefon__in=oxirgi_chat):
        user.telegram_chat_id = oxirgi_chat[user.telefon]
        user.save(update_fields=['telegram_chat_id'])


class Migration(migrations.Migration):
    dependencies = [
        ('accounts', '0004_telegram_bildirishnoma'),
    ]

    operations = [
        migrations.RunPython(chatlarni_ula, migrations.RunPython.noop),
    ]

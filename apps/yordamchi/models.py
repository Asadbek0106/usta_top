from django.db import models


class SuhbatXabari(models.Model):
    """Telegram botdagi AI suhbatining bitta xabari.

    Claude API o'tgan suhbatni eslab qolmaydi: har so'rovda oxirgi xabarlarni o'zimiz yuboramiz.
    Tarix bazada saqlanadi, shuning uchun server qayta ishga tushganda yoki boshqa worker
    javob berganda ham suhbat uzilmaydi. Faqat yakuniy matnlar saqlanadi (asbob natijalari emas).
    """

    class Rol(models.TextChoices):
        MIJOZ = 'user', "Mijoz"
        YORDAMCHI = 'assistant', "Yordamchi"

    chat_id = models.BigIntegerField("Telegram chat ID")
    rol = models.CharField(max_length=10, choices=Rol.choices)
    matn = models.TextField()
    yaratilgan = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Suhbat xabari"
        verbose_name_plural = "AI suhbatlari"
        ordering = ['yaratilgan', 'pk']
        indexes = [models.Index(fields=['chat_id', 'yaratilgan'])]

    def __str__(self):
        return f"{self.chat_id} · {self.get_rol_display()}"

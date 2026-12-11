"""Содержит миграцию данных для пересчета использований промокодов"""

from django.db import migrations


def recalculate_used_count(apps, schema_editor) -> None:
    """Пересчитывает количество использований для всех существующих промокодов

    Args:
        apps:          реестр исторических моделей миграции
        schema_editor: редактор схемы базы данных
    """
    Promocode = apps.get_model('shop', 'Promocode')
    OrderInfo = apps.get_model('shop', 'OrderInfo')
    for promo in Promocode.objects.all():
        promo.used_count = OrderInfo.objects.filter(promocode=promo).count()
        promo.save(update_fields=['used_count'])


def reset_used_count(apps, schema_editor) -> None:
    """Сбрасывает счетчик использований промокодов при откате миграции

    Args:
        apps:          реестр исторических моделей миграции
        schema_editor: редактор схемы базы данных
    """
    Promocode = apps.get_model('shop', 'Promocode')
    Promocode.objects.update(used_count=0)


class Migration(migrations.Migration):
    """Выполняет миграцию данных для заполнения поля used_count промокодов"""

    dependencies = [
        ('shop', '0005_add_promocode_used_count'),
    ]

    operations = [
        migrations.RunPython(recalculate_used_count, reverse_code=reset_used_count),
    ]

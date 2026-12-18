"""Demo catalog: restaurant food + pharmacy goods (in-memory, prices in tenge)."""
from .models import Product


def _p(pid, cat, emoji, price, en, ru, den, dru, rx=False, stock=40):
    return Product(pid, cat, emoji, price, {"en": en, "ru": ru}, {"en": den, "ru": dru}, rx, stock)


CATALOG = [
    # ---- food
    _p("burger", "food", "🍔", 2490, "Classic Burger", "Классический бургер",
       "Beef patty, cheddar, pickles", "Говяжья котлета, чеддер, огурчики"),
    _p("pizza", "food", "🍕", 3990, "Pizza Margherita", "Пицца Маргарита",
       "Tomato, mozzarella, basil, 30 cm", "Томаты, моцарелла, базилик, 30 см"),
    _p("plov", "food", "🍛", 2890, "Almaty Plov", "Алматинский плов",
       "Rice, lamb, carrots, chickpeas", "Рис, баранина, морковь, нут"),
    _p("sushi", "food", "🍣", 4590, "Sushi Set", "Суши-сет",
       "16 pcs: salmon, tuna, avocado", "16 шт: лосось, тунец, авокадо"),
    _p("lagman", "food", "🍜", 2690, "Lagman", "Лагман",
       "Hand-pulled noodles with beef", "Тянутая лапша с говядиной"),
    _p("salad", "food", "🥗", 2190, "Caesar Salad", "Салат Цезарь",
       "Chicken, romaine, parmesan", "Курица, романо, пармезан"),
    _p("baursak", "food", "🥯", 990, "Baursaks", "Баурсаки",
       "10 pcs, fresh and warm", "10 шт, свежие и тёплые"),
    _p("lemonade", "food", "🍋", 890, "Lemonade", "Лимонад",
       "Homemade, 0.5 L", "Домашний, 0,5 л"),
    # ---- pharmacy
    _p("paracetamol", "pharmacy", "💊", 450, "Paracetamol 500 mg", "Парацетамол 500 мг",
       "Fever and pain relief, 20 tabs", "От температуры и боли, 20 таб."),
    _p("vitc", "pharmacy", "🍊", 1890, "Vitamin C 1000", "Витамин C 1000",
       "Effervescent, 20 tabs", "Шипучие, 20 таб."),
    _p("ibuprofen", "pharmacy", "💊", 790, "Ibuprofen 200 mg", "Ибупрофен 200 мг",
       "Anti-inflammatory, 24 tabs", "Противовоспалительное, 24 таб."),
    _p("antiseptic", "pharmacy", "🧴", 990, "Hand Antiseptic", "Антисептик для рук",
       "70% alcohol, 250 ml", "70% спирт, 250 мл"),
    _p("amoxicillin", "pharmacy", "💉", 2590, "Amoxicillin 500 mg", "Амоксициллин 500 мг",
       "Antibiotic, prescription only", "Антибиотик, только по рецепту", rx=True, stock=15),
    _p("thermometer", "pharmacy", "🌡️", 3490, "Digital Thermometer", "Электронный термометр",
       "Result in 10 seconds", "Результат за 10 секунд", stock=10),
    _p("bandage", "pharmacy", "🩹", 590, "Plasters Set", "Набор пластырей",
       "20 pcs, waterproof", "20 шт, водостойкие"),
    _p("cetirizine", "pharmacy", "🌿", 1290, "Cetirizine 10 mg", "Цетиризин 10 мг",
       "Allergy relief, 10 tabs", "От аллергии, 10 таб."),
]

_BY_ID = {p.id: p for p in CATALOG}


def get_product(pid):
    return _BY_ID.get(pid)

import random
import datetime
from faker import Faker

fake = Faker()

def calculate_luhn_checksum(card_num_prefix: str) -> str:
    digits = [int(d) for d in card_num_prefix]
    checksum = 0
    reverse_digits = digits[::-1]
    for i, d in enumerate(reverse_digits):
        if i % 2 == 0:
            d *= 2
            if d > 9:
                d -= 9
        checksum += d
    
    check_digit = (10 - (checksum % 10)) % 10
    return card_num_prefix + str(check_digit)

def verify_luhn_checksum(card_number_str: str) -> bool:
    clean_num = ''.join(filter(str.isdigit, card_number_str))
    if len(clean_num) < 13:
        return False
    digits = [int(d) for d in clean_num]
    checksum = 0
    reverse_digits = digits[::-1]
    for i, d in enumerate(reverse_digits):
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        checksum += d
    return (checksum % 10) == 0

BRAND_CONFIGS = {
    'visa': {'prefix': ['4532', '4916', '4556', '4716'], 'length': 16, 'cvv_length': 3, 'name': 'Visa 💳'},
    'mastercard': {'prefix': ['5120', '5234', '5399', '5412', '5521'], 'length': 16, 'cvv_length': 3, 'name': 'Mastercard 💳'},
    'amex': {'prefix': ['3714', '3782', '3401'], 'length': 15, 'cvv_length': 4, 'name': 'American Express 💳'},
    'discover': {'prefix': ['6011', '6441', '6500'], 'length': 16, 'cvv_length': 3, 'name': 'Discover 💳'},
    'jcb': {'prefix': ['3528', '3589'], 'length': 16, 'cvv_length': 3, 'name': 'JCB 💳'}
}

BANKS = [
  'JPMorgan Chase Bank', 'Bank of America', 'Citibank', 'Wells Fargo', 
  'Capital One', 'Barclays Bank', 'HSBC Global', 'TD Bank'
]

CARD_TYPES = ['Credit Card', 'Debit Card', 'Prepaid Card', 'Virtual Corporate Card']

def generate_credit_card(brand: str = 'visa', mode: str = 'basic', count: int = 1, custom_data: dict = None) -> dict:
    """
    Generates Basic, Advanced, or Custom test credit card details with Luhn validation.
    """
    try:
        mode_clean = (mode or 'basic').lower()

        # Handle Custom Mode
        if mode_clean == 'custom' and custom_data:
            c_brand_raw = custom_data.get('brand', 'visa').lower()
            config = BRAND_CONFIGS.get(c_brand_raw, BRAND_CONFIGS['visa'])
            c_brand = config['name']

            c_num = custom_data.get('cardNumber', '').strip().replace(' ', '')
            if not c_num:
                prefix = random.choice(config['prefix'])
                target_len = config['length']
                needed_digits = target_len - len(prefix) - 1
                raw_number = prefix + ''.join([str(random.randint(0, 9)) for _ in range(needed_digits)])
                c_num = calculate_luhn_checksum(raw_number)

            is_luhn_valid = verify_luhn_checksum(c_num)

            # Format custom number
            if len(c_num) == 15:
                formatted_num = f"{c_num[:4]} {c_num[4:10]} {c_num[10:]}"
            else:
                formatted_num = f"{c_num[:4]} {c_num[4:8]} {c_num[8:12]} {c_num[12:]}"

            c_holder = custom_data.get('cardholder', '').strip().upper() or 'CUSTOM CARDHOLDER'
            c_exp_m = custom_data.get('expMonth', '12')
            c_exp_y = custom_data.get('expYear', '28')
            c_exp = f"{c_exp_m}/{c_exp_y}"
            
            c_cvv = custom_data.get('cvv', '').strip() or '382'
            c_pin = custom_data.get('pin', '').strip() or '1234'
            c_bank = custom_data.get('bankName', '').strip() or 'JPMorgan Chase Bank'
            c_card_type = custom_data.get('cardType', 'Credit Card')
            c_currency = custom_data.get('currency', '$')
            c_bal_raw = custom_data.get('balance', '15000').strip()
            c_balance = f"{c_currency}{c_bal_raw}" if not c_bal_raw.startswith(('$', '€', '£', 'Rs')) else c_bal_raw
            c_limit = f"{c_currency}50,000"
            c_address = custom_data.get('billingAddress', '').strip() or '742 Evergreen Terrace, Springfield, OR 97477'
            c_otp = custom_data.get('otp', '884920').strip() or '884920'

            return {
                "success": True,
                "mode": "custom",
                "isLuhnValid": is_luhn_valid,
                "cardNumber": c_num,
                "formattedNumber": formatted_num,
                "cardholder": c_holder,
                "expDate": c_exp,
                "cvv": c_cvv,
                "brand": c_brand,
                "bankName": c_bank,
                "cardType": c_card_type,
                "pin": c_pin,
                "balance": c_balance,
                "creditLimit": c_limit,
                "billingAddress": c_address,
                "otp": c_otp
            }

        brand_key = (brand or 'visa').lower()
        config = BRAND_CONFIGS.get(brand_key, BRAND_CONFIGS['visa'])
        count = max(1, min(20, int(count or 1)))

        today = datetime.date.today()
        cards_list = []

        for _ in range(count):
            prefix = random.choice(config['prefix'])
            target_len = config['length']
            needed_digits = target_len - len(prefix) - 1

            middle_digits = ''.join([str(random.randint(0, 9)) for _ in range(needed_digits)])
            raw_number = prefix + middle_digits
            full_card_number = calculate_luhn_checksum(raw_number)

            if target_len == 15:
                formatted_num = f"{full_card_number[:4]} {full_card_number[4:10]} {full_card_number[10:]}"
            else:
                formatted_num = f"{full_card_number[:4]} {full_card_number[4:8]} {full_card_number[8:12]} {full_card_number[12:]}"

            exp_year = today.year + random.randint(1, 5)
            exp_month = f"{random.randint(1, 12):02d}"
            exp_date = f"{exp_month}/{str(exp_year)[-2:]}"

            cvv = ''.join([str(random.randint(0, 9)) for _ in range(config['cvv_length'])])
            cardholder = fake.name().upper()

            card_obj = {
                "mode": mode_clean,
                "cardNumber": full_card_number,
                "formattedNumber": formatted_num,
                "cardholder": cardholder,
                "expDate": exp_date,
                "expMonth": exp_month,
                "expYear": str(exp_year),
                "cvv": cvv,
                "brand": config['name']
            }

            if mode_clean == 'advanced':
                issue_year = today.year - random.randint(1, 3)
                issue_month = f"{random.randint(1, 12):02d}"
                issue_date = f"{issue_month}/{str(issue_year)[-2:]}"

                pin = ''.join([str(random.randint(0, 9)) for _ in range(4)])
                bank_name = random.choice(BANKS)
                card_type = random.choice(CARD_TYPES)
                credit_limit = f"${random.randint(5, 50) * 1000:,}"
                balance = f"${random.randint(1, 45) * 100:,}"
                otp = ''.join([str(random.randint(0, 9)) for _ in range(6)])

                street = fake.street_address()
                city = fake.city()
                state = fake.state()
                zip_code = fake.postcode()
                billing_address = f"{street}, {city}, {state} {zip_code}"

                card_obj.update({
                    "issueDate": issue_date,
                    "pin": pin,
                    "bankName": bank_name,
                    "cardType": card_type,
                    "creditLimit": credit_limit,
                    "balance": balance,
                    "otp": otp,
                    "billingAddress": billing_address,
                    "street": street,
                    "city": city,
                    "state": state,
                    "zip": zip_code,
                    "country": "United States 🇺🇸"
                })

            cards_list.append(card_obj)

        main_card = cards_list[0]

        res = {
            "success": True,
            "mode": mode_clean,
            "isLuhnValid": True,
            "cardNumber": main_card["cardNumber"],
            "formattedNumber": main_card["formattedNumber"],
            "cardholder": main_card["cardholder"],
            "expDate": main_card["expDate"],
            "cvv": main_card["cvv"],
            "brand": main_card["brand"],
            "cards": cards_list
        }

        if mode_clean == 'advanced':
            res.update({
                "issueDate": main_card["issueDate"],
                "pin": main_card["pin"],
                "bankName": main_card["bankName"],
                "cardType": main_card["cardType"],
                "creditLimit": main_card["creditLimit"],
                "balance": main_card["balance"],
                "otp": main_card["otp"],
                "billingAddress": main_card["billingAddress"]
            })

        return res
    except Exception as e:
        raise ValueError(f"Credit Card Generation failed: {str(e)}")

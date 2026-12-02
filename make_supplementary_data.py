"""Supplementary transactional and conversational SMS set (separate train and check template pools)."""
import csv
import os
import random

SEED = 42
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'supplementary_messages.csv')

POOLS = {
    'train': {
        'banks': ['HSBC', 'Barclays', 'Lloyds Bank', 'NatWest', 'Santander', 'TSB', 'Metro Bank', 'Virgin Money',
                  'First Direct', 'Co-operative Bank', 'Chase UK', 'Monzo', 'Revolut', 'Royal Bank of Scotland'],
        'shops': ['Amazon', 'Tesco', 'Boots', 'ASOS', 'eBay', 'Argos', 'Uber', 'Netflix'],
        'couriers': ['DPD', 'Evri', 'DHL', 'Yodel', 'Parcelforce'],
        'fake_domains': ['secure-verify-acct.com', 'bank-update-details.net', 'parcel-redelivery-fee.info',
                         'claim-reward-now.biz', 'account-unlock.me'],
        'sites': ['amazon.co.uk/orders', 'evri.com', 'dpd.co.uk', 'nhs.uk', 'netflix.com/account', 'tesco.com'],
        'legit': {
            'otp': [
                '{code} is your OTP for {purpose} at {shop}. It is valid for {mins} minutes. Do not share it with anyone. {bank}',
                'Dear Customer, {code} is the One Time Password for your {purpose} of {amount}. Do not disclose it to anyone. {bank}',
                'Your {bank} verification code is {code}. Never share this code, not even with bank staff.',
                'Use {code} to log in to {bank} online banking. If you did not request this, please ignore this message.',
                'OTP {code} for txn of {amount} on your card ending {last4} at {shop} on {date}. Do not share the OTP. {bank}',
                '{bank}: Your security code is {code}. It expires in {mins} minutes. We will never call to ask for it.',
                '{code} is your one-time password to approve a payment of {amount} to {shop}. Do not share this OTP. {bank}',
                'Your {bank} passcode for adding a new payee is {code}. If this was not you, call the number on the back of your card.',
                'Transaction PIN {code} for your purchase of {amount} on {date}. Keep it private. {bank}',
            ],
            'alert': [
                'Dear Customer, your A/c XX{last4} is debited by {amount} on {date} {time}. Avl Bal {amount2}. {bank}',
                'Your a/c XX{last4} has been credited with {amount} on {date}. Available balance {amount2}. {bank}',
                '{bank}: A payment of {amount} to {shop} was made from your card ending {last4} on {date}.',
                'Salary of {amount} has been credited to your account ending {last4} on {date}. {bank}',
                'Your {shop} bill of {amount} was paid successfully on {date}. Ref {ref}. {bank}',
                'Dear Customer, your fund transfer of {amount} to account XX{last4} was successful on {date} {time}. {bank}',
                '{amount} withdrawn at ATM from your account ending {last4} on {date} {time}. Balance {amount2}. {bank}',
                'You received {amount} from a mobile transfer into account {last4} on {date}. {bank}',
                '{bank}: Your card ending {last4} was used for {amount} at {shop} on {date} {time}. Not you? Call the number on your card.',
                'Your monthly statement for account XX{last4} is ready in the {bank} app.',
            ],
            'service': [
                'Your {shop} order {ref} has been dispatched and will arrive on {date}.',
                '{courier}: your parcel {ref} will be delivered today between {time} and 6pm.',
                'Reminder: your appointment is on {date} at {time}. Reply C to cancel.',
                'Your {shop} refund of {amount} has been processed and will reach your account in 3-5 days.',
                'Thanks for your payment of {amount}. Your receipt number is {ref}.',
                'Your {shop} order {ref} is out for delivery. Track it at {site}.',
                'Your {shop} membership renews on {date} for {amount}. Manage it at {site}.',
                'Your GP appointment is confirmed for {date} at {time}. To rearrange visit {site}.',
            ],
            'casual': [
                'Feel free to call me whenever you are ready.',
                'Are you free {when}? Fancy a coffee?',
                'I am free after {time}, feel free to drop by.',
                'Feel free to bring a friend to the party on {date}.',
                'Got some free time {when}, want to catch up?',
                'The museum is free on Sundays, shall we go?',
                'Parking is free after {time} so just come straight over.',
                'Let me know when you are free and I will book the table.',
                'Feel free to use my laptop while I am out.',
                'Is the gym free for students or do we have to pay?',
            ],
        },
        'spam': {
            'otp_phish': [
                'Dear Customer, your {bank} account will be blocked today. Share the OTP sent to you with our officer on {phone} to keep it active.',
                'URGENT: To stop the transaction of {amount} reply with the OTP you just received. {bank} security team.',
                'Your {bank} card has been suspended. Verify now at {fake} and enter the code we sent you.',
                'Dear Customer, your ID check is pending and your account will be frozen. Update your details at {fake} immediately.',
            ],
            'delivery': [
                '{courier}: your parcel is on hold due to unpaid customs of {amount}. Pay now at {fake} to release it.',
                'We missed you! Your package could not be delivered. Reschedule and pay {amount} at {fake}.',
            ],
            'prize': [
                'Congratulations! You have been selected for a FREE {prize}. Call {phone} now to claim before midnight.',
                'You have WON {amount} cash in our customer draw! Text CLAIM to {short} to receive your prize.',
                'FREE entry: win a {prize} today! Reply YES to {short}. T&Cs apply.',
                'Get a pre-approved loan of {amount} with no documents. Call {phone} today, limited offer!',
            ],
        },
    },
    'check': {
        'banks': ['Halifax', 'Nationwide', 'Starling', 'Bank of Scotland', 'Tide', 'Clydesdale Bank', 'Danske Bank',
                  'Ulster Bank', 'Coventry Building Society'],
        'shops': ["Sainsbury's", 'Zara', 'Spotify', 'Just Eat', 'IKEA', 'Booking.com'],
        'couriers': ['Royal Mail', 'UPS', 'FedEx', 'Amazon Logistics'],
        'fake_domains': ['verify-banking-secure.com', 'id-renewal-portal.net', 'customs-fee-payment.info',
                         'gift-winner-claim.biz'],
        'sites': ['royalmail.com', 'ups.com', 'spotify.com'],
        'legit': {
            'otp': [
                'Dear Customer,OTP for online payment on {date} {time} of {amount} is {code} NEVER SHARE THE OTP WITH ANYONE. {bank}',
                '{code} is your {bank} authentication code for a purchase of {amount} at {shop}. Valid {mins} mins. Never share it.',
                'Your one-time passcode is {code}. {bank} will never ask you for this code.',
                'Login OTP for {bank} mobile banking is {code}. Do not share it with anyone including bank staff.',
            ],
            'alert': [
                'Dear Customer, £{num} has been withdrawn from your A/C ##{last4} on {date}. Balance: £{num2}. {bank}',
                '{bank} Alert: {amount} spent on your credit card XX{last4} at {shop} on {date} {time}.',
                'Your account {last4} was credited by {amount} via mobile transfer on {date}. {bank}',
                'Dear Customer, your loan repayment of {amount} has been debited on {date}. Thank you. {bank}',
            ],
            'service': [
                '{courier}: we will deliver your item {ref} on {date}. Track it in our app.',
                'Your table for two at {time} on {date} is confirmed. See you soon.',
                'Your {shop} subscription renews on {date}. No action is needed.',
            ],
            'casual': [
                'Feel free to message me if anything changes.',
                'Are you free on {date}? Mum wants us over for dinner.',
                'Please feel free to ask questions after the lecture.',
                'I have a free afternoon {when}, shall we go shopping?',
                'Entry is free for kids so bring the little ones.',
                'Feel free',
                'feel free to reach out anytime',
            ],
        },
        'spam': {
            'otp_phish': [
                '{bank}: suspicious login detected. Confirm your identity at {fake} or your account will be closed in 24 hours.',
                'Dear Customer, we are refunding {amount}. Please send us the OTP you receive now to complete the refund. {bank}',
                'Your {bank} debit card is blocked. Call {phone} and give the code sent to you to unblock it.',
            ],
            'delivery': [
                '{courier}: a delivery fee of {amount} is due. Your parcel will be returned unless you pay at {fake}.',
            ],
            'prize': [
                'Fr33 {prize} for you! Text WIN to {short} n0w to claim your reward.',
                'You are our lucky winner of {amount}! Claim it by calling {phone} before tonight.',
                'FREE {prize} giveaway! Click {fake} to collect your gift today.',
            ],
        },
    },
}

PURPOSES = ['online payment', 'card payment', 'login', 'fund transfer', 'bill payment', 'new device registration']
PRIZES = ['iPhone 15', 'holiday to Dubai', 'Samsung TV', '£500 voucher', 'gaming laptop']
WHEN = ['tonight', 'this weekend', 'tomorrow', 'on Friday', 'later today']


def amount(rng):
    value = rng.choice([rng.randint(5, 999), rng.randint(1000, 99999)])
    cents = rng.choice(['', '.00', f'.{rng.randint(10, 99)}'])
    # British pounds only, written with the symbol or the currency code
    style = rng.choice(['£{v}', '£{v}', '£{v}', 'GBP {v}', '{v} GBP'])
    return style.format(v=f'{value:,}{cents}')


def date(rng):
    d, m, y = rng.randint(1, 28), rng.randint(1, 12), rng.choice([2025, 2026])
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    return rng.choice([f'{d:02d}/{m:02d}/{y}', f'{d:02d}-{months[m - 1]}-{y % 100}', f'{y}-{m:02d}-{d:02d}', f'{d} {months[m - 1]}'])


def time_(rng):
    h, mi, s = rng.randint(0, 23), rng.randint(0, 59), rng.randint(0, 59)
    return rng.choice([f'{h:02d}:{mi:02d}:{s:02d}', f'{h:02d}:{mi:02d}', f'{h % 12 + 1}:{mi:02d}pm'])


def fill(template, pool, rng):
    return template.format(
        code=rng.randint(100000, 999999) if rng.random() < 0.8 else rng.randint(1000, 9999),
        purpose=rng.choice(PURPOSES), shop=rng.choice(pool['shops']), bank=rng.choice(pool['banks']),
        courier=rng.choice(pool['couriers']), site=rng.choice(pool['sites']), fake=rng.choice(pool['fake_domains']), mins=rng.choice([3, 5, 10, 15]),
        amount=amount(rng), amount2=amount(rng), num=f'{rng.randint(100, 99999):,}', num2=f'{rng.randint(1000, 999999):,}',
        last4=rng.randint(1000, 9999), date=date(rng), time=time_(rng), ref=f'{rng.choice("ABCDEFGHJK")}{rng.randint(10**6, 10**7)}',
        phone=rng.choice(['0800 ', '+44 7', '0300 ', '0345 ']) + str(rng.randint(10**6, 10**7 - 1)),
        short=rng.randint(60000, 89999), prize=rng.choice(PRIZES), when=rng.choice(WHEN))


def build(split, n_per_template, rng):
    pool, rows = POOLS[split], []
    for label, cls in [(0, 'legit'), (1, 'spam')]:
        for group, templates in pool[cls].items():
            for template in templates:
                seen = set()
                n = 1 if '{' not in template else n_per_template
                for _ in range(n * 4):
                    text = fill(template, pool, rng)
                    if text not in seen:
                        seen.add(text)
                        rows.append({'split': split, 'label': label, 'group': group, 'text': text})
                    if len(seen) == n:
                        break
    return rows


def main():
    rows = build('train', 8, random.Random(SEED)) + build('check', 6, random.Random(SEED + 1))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['split', 'label', 'group', 'text'])
        writer.writeheader()
        writer.writerows(rows)
    print(f'{len(rows)} messages written to {OUT}')


if __name__ == '__main__':
    main()

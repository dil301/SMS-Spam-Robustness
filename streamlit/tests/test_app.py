import os
import sys
import time

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
APP_DIR = os.path.dirname(HERE)
sys.path.insert(0, APP_DIR)

from sms_utils import Detector, normalise  # noqa: E402

SPAM = 'Congratulations! You have won a £1000 prize. Call 09061701461 now to claim your reward.'
HAM = 'Hi mum, the train is running late so I will be home around 7. Can you save me some dinner?'

LEGITIMATE = [
    'Dear Customer,OTP for online payment on 11/01/2026 18:48:38 of £2,500.00 is 597872 '
    'NEVER SHARE THE OTP WITH ANYONE. Halifax',
    'Dear Customer, your account XX1234 has been debited by £1,500 on 12/01/2026. '
    'Available balance £25,300. Nationwide',
    'Your verification code is 482913. Do not share this code with anyone. HSBC',
    'feel free',
    'Feel free to call me if you need anything',
    'Are you free tonight? Fancy dinner?',
]
UNWANTED = [
    SPAM,
    'FREE entry to win a brand new iPhone! Text WIN to 80086 now',
    'C0ngratulati0ns! U have w0n a pr1ze. Cl aim it now by calling 09061701461.',
    'Dear Customer, your account is locked. Share the OTP sent to you with our agent on 0800123456 to unlock it.',
    'Your bank account has been suspended. Verify your details at secure-bank-login.com to restore access',
]


@pytest.fixture(scope='module')
def detector():
    return Detector()


def test_normalise_replaces_links_numbers_and_amounts():
    out = normalise('Win £500 now! Visit www.example.com or call 07700 900123, mail a@b.com')
    assert {'moneytoken', 'urltoken', 'phonetoken', 'emailtoken'} <= set(out.split())
    assert '07700' not in out and 'example' not in out


def test_normalise_handles_currency_codes_dates_and_times():
    out = normalise('GBP 2,500.00 paid on 11/01/2026 18:48:38, 300 GBP on 12-Jan-26')
    assert out.split().count('moneytoken') == 2
    assert out.split().count('datetoken') == 2 and 'timetoken' in out


def test_normalise_collapses_spaces():
    assert normalise('hello     there\n\nfriend') == 'hello there friend'


def test_prediction_fields(detector):
    r = detector.predict(SPAM)
    assert r['label'] in {'Legitimate', 'Unwanted (spam or scam)'}
    assert 0.5 <= r['confidence'] <= 1.0
    assert 0.0 <= r['probability_unwanted'] <= 1.0


@pytest.mark.parametrize('message', LEGITIMATE)
def test_legitimate_messages_pass(detector, message):
    assert not detector.predict(message)['is_unwanted']


@pytest.mark.parametrize('message', UNWANTED)
def test_unwanted_messages_are_flagged(detector, message):
    assert detector.predict(message)['is_unwanted']


def test_ordinary_message_is_not_flagged(detector):
    assert not detector.predict(HAM)['is_unwanted']


def test_casual_free_is_not_marked_suspicious(detector):
    words = dict(detector.predict('feel free')['key_words'])
    assert words.get('free', 0) <= 0


def test_explanation_uses_words_from_the_message(detector):
    r = detector.predict(SPAM)
    assert r['key_words']
    tokens = set(r['normalised'].split())
    assert all(word in tokens for word, _ in r['key_words'])


def test_empty_message_does_not_crash(detector):
    r = detector.predict('   ')
    assert r['label'] in {'Legitimate', 'Unwanted (spam or scam)'}


def test_response_time(detector):
    start = time.perf_counter()
    for _ in range(20):
        detector.predict(SPAM)
    assert (time.perf_counter() - start) / 20 < 1.0


def test_web_page_classifies_a_message():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(os.path.join(APP_DIR, 'app.py'), default_timeout=60).run()
    assert not at.exception
    at.text_area(key='message').input(SPAM).run()
    at.button[0].click().run()
    assert not at.exception
    assert 'Unwanted (spam or scam)' in ' '.join(m.value for m in at.markdown)


def test_example_dropdown_fills_message_box():
    from streamlit.testing.v1 import AppTest
    import ast
    tree = ast.parse(open(os.path.join(APP_DIR, 'app.py'), encoding='utf-8').read())
    EXAMPLES = next(ast.literal_eval(n.value) for n in tree.body
                    if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'EXAMPLES')
    at = AppTest.from_file(os.path.join(APP_DIR, 'app.py'), default_timeout=60).run()
    for name, text in EXAMPLES.items():
        at.selectbox(key='example').select(name).run()
        assert not at.exception
        assert at.text_area(key='message').value == text
    at.selectbox(key='example').select('(none)').run()
    assert at.text_area(key='message').value == ''
    # the user can still type their own text after picking an example
    at.selectbox(key='example').select('Prize scam').run()
    at.text_area(key='message').input('my own text').run()
    assert at.text_area(key='message').value == 'my own text'

import html

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

from sms_utils import Detector, readable, PLACEHOLDERS

st.set_page_config(page_title='SMS spam and scam detector', layout='centered')

EXAMPLES = {
    'Prize scam': 'Congratulations! You have won a £1000 prize. Call 09061701461 now to claim your reward.',
    'Delivery scam': 'Royal Mail: your parcel is waiting. Pay the £1.99 redelivery fee at royalmail-redelivery.com today.',
    'Reworded scam': 'C0ngratulati0ns! U have w0n a pr1ze. Cl aim it now by calling 09061701461.',
    'Bank OTP': 'Dear Customer, OTP for online payment on 11/01/2026 18:48:38 of £2,500.00 is 597872. '
                'NEVER SHARE THE OTP WITH ANYONE. Halifax',
    'OTP scam': 'Dear Customer, your account is locked. Share the OTP sent to you with our agent on 0800123456 to unlock it.',
    'Normal message': 'Hi mum, the train is running late so I will be home around 7. Feel free to start dinner without me.',
}


@st.cache_resource
def get_detector():
    return Detector()


st.title('SMS spam and scam detector')
st.write('Paste a text message to check whether it looks legitimate or unwanted. '
         'The result shows how confident the model is and which words influenced the decision most.')

try:
    detector = get_detector()
except FileNotFoundError as err:
    st.error(str(err))
    st.stop()

with st.sidebar:
    st.subheader('About')
    st.write(f'Model in use: **{detector.name}**')
    st.write(f'Decision threshold: **{detector.threshold:.2f}**')
    st.write('Links, e-mail addresses, money amounts, dates, times and phone numbers are replaced with '
             'placeholders before classification.')
    st.write('Messages are processed in memory only and are never stored.')

def fill_example():
    # copy the chosen example into the message box; '(none)' clears it
    st.session_state['message'] = EXAMPLES.get(st.session_state['example'], '')


st.selectbox('Try an example, or write your own below', ['(none)'] + list(EXAMPLES),
             key='example', on_change=fill_example)
message = st.text_area('Message', height=130, key='message')

if st.button('Check message', type='primary'):
    if not message.strip():
        st.warning('Please enter a message first.')
    else:
        result = detector.predict(message)
        unwanted = result['is_unwanted']
        colour = '#C0392B' if unwanted else '#1E8449'
        background = '#FDEDEC' if unwanted else '#E9F7EF'
        st.markdown(
            f"<div style='border-left: 6px solid {colour}; background: {background}; padding: 0.8rem 1rem; "
            f"border-radius: 6px; margin-bottom: 0.8rem;'>"
            f"<span style='font-size: 1.3rem; font-weight: 600; color: {colour};'>{html.escape(result['label'])}</span>"
            f"<br><span style='color: #444;'>Confidence {result['confidence']:.0%}</span></div>",
            unsafe_allow_html=True)
        st.progress(result['probability_unwanted'], text='Likelihood of being unwanted')

        if result['key_words']:
            st.subheader('Words behind the decision')
            # red: towards unwanted, green: towards legitimate
            effects = {w.lower(): e for w, e in result['key_words']}
            marked = []
            for token in result['normalised'].split():
                shown = html.escape(f'[{readable(token)}]' if token.lower() in PLACEHOLDERS else token)
                e = effects.get(token.lower())
                if e is None:
                    marked.append(shown)
                else:
                    tint = '#F5B7B1' if e > 0 else '#ABEBC6'
                    marked.append(f"<span style='background: {tint}; padding: 1px 4px; border-radius: 4px; "
                                  f"font-weight: 600;'>{shown}</span>")
            st.markdown(f"<div style='line-height: 2;'>{' '.join(marked)}</div>", unsafe_allow_html=True)

            chart = pd.DataFrame({'Word': [readable(w) for w, _ in result['key_words']],
                                  'Effect': [e for _, e in result['key_words']]})
            chart['Direction'] = np.where(chart['Effect'] > 0, 'towards unwanted', 'towards legitimate')
            bars = alt.Chart(chart).mark_bar(cornerRadiusEnd=3).encode(
                y=alt.Y('Word:N', sort='-x', title=None),
                x=alt.X('Effect:Q', title='Effect on the decision'),
                color=alt.Color('Direction:N', title=None, legend=alt.Legend(orient='bottom'),
                                scale=alt.Scale(domain=['towards unwanted', 'towards legitimate'],
                                                range=['#E4572E', '#2E86AB'])),
                tooltip=['Word', alt.Tooltip('Effect:Q', format='.3f')],
            ).properties(height=alt.Step(32))
            st.altair_chart(bars, use_container_width=True)
            rows = [{'Word': readable(w),
                     'Effect': 'towards unwanted' if e > 0 else 'towards legitimate',
                     'Strength': round(abs(e), 3)} for w, e in result['key_words']]
            st.table(rows)
        st.caption(f"Checked in {result['seconds'] * 1000:.0f} ms.")

import io
import pandas as pd
import streamlit as st
from PIL import Image
from attacks import ATTACKS, apply_attack
from evaluation import evaluate
from watermark import embed, extract, png_bytes

st.set_page_config(page_title='RIVET | Sprint 2', layout='wide')
st.title('RIVET')
st.caption('DWT-DCT invisible watermarking | Sprint 2: robustness evaluation')

embed_tab, verify_tab, lab_tab = st.tabs(['Embed', 'Verify', 'Robustness Lab'])

with embed_tab:
    uploaded = st.file_uploader('Unggah citra', type=['png', 'jpg', 'jpeg', 'webp'])
    c1, c2, c3 = st.columns(3)
    asset_id = c1.text_input('Asset ID', 'RIVET-01')
    key = c2.text_input('Kunci rahasia', type='password', key='embed_key')
    strength = c3.slider('Embedding strength', 8, 80, 40)
    if st.button('Embed Watermark', type='primary'):
        if uploaded is None:
            st.warning('Unggah citra terlebih dahulu.')
        else:
            try:
                original = Image.open(uploaded).convert('RGB')
                watermarked, stats = embed(original, asset_id, key, strength)
                st.session_state.pop('results', None)
                st.session_state['experiment'] = {
                    'original': original, 'watermarked': watermarked,
                    'asset_id': asset_id, 'key': key, 'strength': strength,
                }
                a, b = st.columns(2)
                a.image(original, caption='Asli', use_container_width=True)
                b.image(watermarked, caption='Ber-watermark', use_container_width=True)
                x, y = st.columns(2)
                x.metric('PSNR', f"{stats['psnr']:.2f} dB")
                y.metric('SSIM', f"{stats['ssim']:.4f}")
                st.download_button('Unduh PNG', png_bytes(watermarked), 'rivet_watermarked.png', 'image/png')
            except Exception as error:
                st.error(str(error))

with verify_tab:
    candidate = st.file_uploader('Unggah citra kandidat', type=['png', 'jpg', 'jpeg', 'webp'], key='candidate')
    verify_key = st.text_input('Kunci rahasia', type='password', key='verify_key')
    if st.button('Verifikasi'):
        if candidate is None:
            st.warning('Unggah citra kandidat terlebih dahulu.')
        else:
            try:
                found = extract(Image.open(candidate), verify_key)
                if found is None:
                    st.error('Watermark tidak ditemukan atau kunci salah.')
                else:
                    st.success(f'Watermark ditemukan: {found}')
            except Exception as error:
                st.error(str(error))

with lab_tab:
    experiment = st.session_state.get('experiment')
    if experiment is None:
        st.info('Lakukan embedding pada tab Embed terlebih dahulu.')
    else:
        method = st.selectbox('Jenis manipulasi', list(ATTACKS))
        value = st.select_slider('Parameter', options=ATTACKS[method])
        if st.button('Jalankan satu pengujian'):
            attacked = apply_attack(experiment['watermarked'], method, value)
            result = evaluate(experiment['original'], attacked, experiment['asset_id'], experiment['key'])
            a, b = st.columns(2)
            a.image(experiment['watermarked'], caption='Sebelum serangan', use_container_width=True)
            b.image(attacked, caption='Setelah serangan', use_container_width=True)
            st.dataframe(pd.DataFrame([{'Attack': method, 'Parameter': value, **result}]), hide_index=True)
            st.download_button('Unduh citra hasil serangan', png_bytes(attacked), 'rivet_attacked.png', 'image/png')
        if st.button('Jalankan seluruh parameter'):
            rows = []
            progress = st.progress(0)
            tasks = [(name, param) for name, params in ATTACKS.items() for param in params]
            for index, (name, param) in enumerate(tasks, 1):
                attacked = apply_attack(experiment['watermarked'], name, param)
                result = evaluate(experiment['original'], attacked, experiment['asset_id'], experiment['key'])
                rows.append({'Attack': name, 'Parameter': param, 'Strength': experiment['strength'], **result})
                progress.progress(index / len(tasks))
            data = pd.DataFrame(rows)
            st.session_state['results'] = data
        data = st.session_state.get('results')
        if data is not None:
            st.subheader('Hasil eksperimen')
            st.dataframe(data, use_container_width=True, hide_index=True)
            st.bar_chart(data.groupby('Attack', as_index=True)['BER'].mean())
            st.download_button('Ekspor CSV', data.to_csv(index=False).encode('utf-8'), 'rivet_sprint2_results.csv', 'text/csv')
            st.caption('BER dibandingkan dengan paket watermark yang diketahui. Verified berdasarkan marker dan checksum.')

st.caption('Crop menggunakan padding pada posisi semula. Crop bebas tanpa informasi alignment belum didukung.')

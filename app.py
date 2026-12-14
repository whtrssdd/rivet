import streamlit as st
from PIL import Image
from watermark import embed, extract, png_bytes

st.set_page_config(page_title='RIVET Sprint 1', layout='wide')
st.title('RIVET | Sprint 1')
st.caption('Invisible watermark DWT-DCT: embedding, ekstraksi, PSNR, SSIM')
tab_embed, tab_verify = st.tabs(['Embed Watermark', 'Verify Watermark'])
with tab_embed:
    upload = st.file_uploader('Unggah citra PNG/JPEG/WebP', type=['png', 'jpg', 'jpeg', 'webp'])
    asset = st.text_input('Asset ID', value='RIVET-01')
    key = st.text_input('Kunci rahasia', type='password', key='embed_key')
    strength = st.slider('Embedding strength', 8, 80, 40)
    if st.button('Embed', type='primary'):
        if upload is None:
            st.warning('Unggah citra terlebih dahulu.')
        else:
            try:
                original = Image.open(upload).convert('RGB')
                watermarked, values = embed(original, asset, key, strength)
                c1, c2 = st.columns(2)
                c1.image(original, caption='Citra asli', use_container_width=True)
                c2.image(watermarked, caption='Citra ber-watermark', use_container_width=True)
                st.metric('PSNR', f"{values['psnr']:.2f} dB")
                st.metric('SSIM', f"{values['ssim']:.4f}")
                st.write(f"Ukuran paket: {values['payload_bits']} bit sebelum repetisi")
                st.download_button('Unduh hasil PNG', png_bytes(watermarked), 'rivet_watermarked.png', 'image/png')
            except Exception as error:
                st.error(str(error))
with tab_verify:
    candidate = st.file_uploader('Unggah citra ber-watermark', type=['png', 'jpg', 'jpeg', 'webp'], key='verify_file')
    verify_key = st.text_input('Kunci rahasia', type='password', key='verify_key')
    if st.button('Verifikasi'):
        if candidate is None:
            st.warning('Unggah citra terlebih dahulu.')
        else:
            try:
                message = extract(Image.open(candidate), verify_key)
                if message is None:
                    st.error('Watermark tidak ditemukan atau kunci salah.')
                else:
                    st.success(f'Watermark ditemukan: {message}')
            except Exception as error:
                st.error(str(error))
st.info('Sprint 1 belum mencakup serangan JPEG, blur, noise, resize, crop, BER, atau dashboard robustness.')

import streamlit as st

st.title("Checkbox Example")

is_checked = st.checkbox("Enable this option")

if is_checked:
    st.write("Checkbox is checked!")
else:
    st.write("Checkbox is unchecked.")
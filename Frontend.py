import streamlit as st
import time
import requests
import clientRequests
from pathlib import Path


def dummy_stream(tokens):
    for word in tokens.split(" "):
        time.sleep(0.06)
        yield word + " "
        time.sleep(0.1)


# def upload_file(thread_id):
#     with st.sidebar:
#         uploaded_file = st.file_uploader("Upload a PDF", type="pdf")
#         #folder_path = Path("uploads/"+thread_id)
#         if uploaded_file:
#             new_filename = "doc_1"
#          # Save the file bytes with the new name
#             with open(new_filename, "wb") as f:
#                 f.write(uploaded_file.getbuffer())
#             st.success(f"Loaded: {uploaded_file.name}")


images = ["human.png",
          "https://cdn-icons-png.flaticon.com/512/4712/4712027.png",
          "https://thumbs.dreamstime.com/b/blue-smiley-face-button-15880828.jpg"]






st.header("Demo ChatBot")



with  st.sidebar:
    st.title("Powered By Gemini")




# col1, col2 = st.columns(2)

if "thread_id" not in st.session_state:
    new_connection = clientRequests.create_new_connection().json()
    if new_connection['result'] == True:
        st.session_state.thread_id = str(new_connection['thread_id'])
        print(st.session_state.thread_id)

    else:
        st.markdown("Could not establish connection... " + new_connection['result'])
        st.stop()


if "messages" not in st.session_state:
    st.session_state.messages = []


for message in st.session_state.messages:
    with st.chat_message(message["role"],avatar=message['avatar']):
        st.markdown(message["content"])


# with st.bottom:

#     with col1:
user_question = st.chat_input("Type Your question here")
try:
    if user_question:
        response = clientRequests.send_query(query=user_question,thread_id=st.session_state.thread_id)

except Exception as e:
    st.markdown(e)
    st.stop()


# response = {"response":"TEST"}
if user_question:
    
    st.session_state.messages.append({"role": "user", "content": user_question,"avatar":images[0]})
    with st.chat_message("user",avatar=images[0]):
        st.markdown(user_question)      
    
    print(response)

    with st.chat_message("assistant", avatar=images[1]):

        

    
        st.markdown(response['response'])
    

    st.session_state.messages.append({"role": "assistant", "content": response['response'],"avatar":images[1]})


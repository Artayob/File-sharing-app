import streamlit as st
import socket
import os

BUFFER_SIZE = 1024
PORT = 5001

def send_file_ui():
    st.subheader("Send a File")
    file = st.file_uploader("Choose a file to send", type=None)
    receiver_ip = st.text_input("Receiver IP Address", "127.0.0.1")

    if st.button("Send File") and file and receiver_ip:
        filename = file.name
        filepath = os.path.join("temp", filename)
        os.makedirs("temp", exist_ok=True)
        with open(filepath, "wb") as f:
            f.write(file.read())

        filesize = os.path.getsize(filepath)
        s = socket.socket()
        s.bind(("0.0.0.0", PORT))
        s.listen(1)
        st.info(f"Waiting for receiver to connect on port {PORT}...")
        conn, addr = s.accept()
        st.success(f"Connected to {addr}")

        conn.send(f"{filename}|{filesize}".encode())

        with open(filepath, "rb") as f:
            while chunk := f.read(BUFFER_SIZE):
                conn.send(chunk)

        conn.close()
        s.close()
        st.success("File sent successfully!")

def receive_file_ui():
    st.subheader(" Receive a File")
    sender_ip = st.text_input("Sender IP Address", "127.0.0.1")

    if st.button("Receive File") and sender_ip:
        s = socket.socket()
        s.connect((sender_ip, PORT))

        metadata = s.recv(BUFFER_SIZE).decode()
        filename, filesize = metadata.split('|')
        filesize = int(filesize)

        save_path = os.path.join("received", filename)
        os.makedirs("received", exist_ok=True)

        with open(save_path, "wb") as f:
            received = 0
            while received < filesize:
                chunk = s.recv(BUFFER_SIZE)
                if not chunk:
                    break
                f.write(chunk)
                received += len(chunk)

        s.close()
        st.success(f"File received and saved as: {save_path}")

def main():
    st.title("File Sharing App")
    mode = st.radio("Choose Mode", ["Send", "Receive"])

    if mode == "Send":
        send_file_ui()
    else:
        receive_file_ui()

if __name__ == "__main__":
    main()

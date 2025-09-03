import streamlit as st
import socket
import os

PORT = 5050  # Use a less common port to avoid conflicts
BUFFER_SIZE = 1024

def send_file(file, receiver_ip):
    try:
        filename = file.name
        filepath = os.path.join("temp", filename)
        os.makedirs("temp", exist_ok=True)
        with open(filepath, "wb") as f:
            f.write(file.getbuffer())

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
        st.success("✅ File sent successfully!")

    except Exception as e:
        st.error(f"Error sending file: {e}")

def receive_file(sender_ip):
    try:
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
        st.success(f"✅ File received and saved as: {save_path}")

    except Exception as e:
        st.error(f"Error receiving file: {e}")

def main():
    st.title("🔗 Local File Sharing App")
    mode = st.radio("Choose Mode", ["Send", "Receive"])

    if mode == "Send":
        file = st.file_uploader("Choose a file to send")
        receiver_ip = st.text_input("Receiver IP Address", "127.0.0.1")
        if st.button("Send File") and file and receiver_ip:
            send_file(file, receiver_ip)

    else:
        sender_ip = st.text_input("Sender IP Address", "127.0.0.1")
        if st.button("Receive File") and sender_ip:
            receive_file(sender_ip)

if __name__ == "__main__":
    main()
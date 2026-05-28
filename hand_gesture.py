import cv2
import mediapipe as mp
import numpy as np
import time

# ========== SETUP DETEKSI TANGAN ==========
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.5)

# Variabel global
current_finger_count = 0
current_message = ""

def count_fingers(hand_landmarks):
    """Menghitung jumlah jari yang terangkat"""
    fingertips = [8, 12, 16, 20]
    thumb_tip = 4
    thumb_ip = 3
    
    finger_count = 0
    
    # Ibu jari
    if hand_landmarks.landmark[thumb_tip].x > hand_landmarks.landmark[thumb_ip].x:
        finger_count += 1
    
    # 4 jari lainnya
    for tip in fingertips:
        if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y:
            finger_count += 1
    
    return finger_count

def get_message(finger_count):
    """Pesan berdasarkan jumlah jari"""
    if finger_count == 1:
        return "HALO"
    elif finger_count == 2:
        return "APA KABAR"
    elif finger_count == 3:
        return "NGAPAIN AJA"
    elif finger_count == 4:
        return "JAGA KESEHATAN"
    elif finger_count == 5:
        return "BYE BYE"
    else:
        return ""

def draw_text_with_effects(img, text, x, y, font_scale, thickness, shadow_offset=3):
    """Membuat tulisan dengan efek shadow dan glow"""
    
    # Efek 1: Shadow (bayangan hitam)
    cv2.putText(img, text, (x + shadow_offset, y + shadow_offset), 
                cv2.FONT_HERSHEY_SIMPLEX, font_scale, (0, 0, 0), thickness + 2)
    
    # Efek 2: Outline (garis tepi)
    cv2.putText(img, text, (x - 1, y - 1), cv2.FONT_HERSHEY_SIMPLEX, font_scale, (0, 0, 0), thickness + 1)
    cv2.putText(img, text, (x - 1, y + 1), cv2.FONT_HERSHEY_SIMPLEX, font_scale, (0, 0, 0), thickness + 1)
    cv2.putText(img, text, (x + 1, y - 1), cv2.FONT_HERSHEY_SIMPLEX, font_scale, (0, 0, 0), thickness + 1)
    cv2.putText(img, text, (x + 1, y + 1), cv2.FONT_HERSHEY_SIMPLEX, font_scale, (0, 0, 0), thickness + 1)
    
    # Efek 3: Tulisan utama (putih)
    cv2.putText(img, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, font_scale, (255, 255, 255), thickness)

def draw_glow_text(img, text, x, y, font_scale, thickness):
    """Membuat tulisan dengan efek glow (cahaya)"""
    # Glow effect dengan multiple layer
    for i in range(10, 0, -1):
        alpha = i / 10
        glow_color = (int(255 * alpha), int(255 * alpha), int(255 * alpha))
        cv2.putText(img, text, (x - i, y), cv2.FONT_HERSHEY_SIMPLEX, 
                    font_scale, glow_color, thickness + 2)
        cv2.putText(img, text, (x + i, y), cv2.FONT_HERSHEY_SIMPLEX, 
                    font_scale, glow_color, thickness + 2)
        cv2.putText(img, text, (x, y - i), cv2.FONT_HERSHEY_SIMPLEX, 
                    font_scale, glow_color, thickness + 2)
        cv2.putText(img, text, (x, y + i), cv2.FONT_HERSHEY_SIMPLEX, 
                    font_scale, glow_color, thickness + 2)
    
    # Tulisan utama
    cv2.putText(img, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, font_scale, (255, 255, 255), thickness)

def draw_pulse_animation(img, text, x, y, font_scale, thickness, pulse_value):
    """Membuat tulisan dengan efek berdenyut (pulse)"""
    # Skala berubah-ubah berdasarkan pulse
    scale_variation = 0.1 * pulse_value
    current_scale = font_scale + scale_variation
    
    # Ukuran teks untuk centering
    (text_w, text_h), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, current_scale, thickness)
    
    # Recalculate position agar tetap center
    current_x = x + (font_scale * 100) - (current_scale * 100)
    
    # Shadow
    cv2.putText(img, text, (int(current_x + 5), y + 5), 
                cv2.FONT_HERSHEY_SIMPLEX, current_scale, (0, 0, 0), thickness + 2)
    
    # Outline
    cv2.putText(img, text, (int(current_x - 2), y - 2), 
                cv2.FONT_HERSHEY_SIMPLEX, current_scale, (0, 0, 0), thickness + 1)
    
    # Teks utama
    cv2.putText(img, text, (int(current_x), y), 
                cv2.FONT_HERSHEY_SIMPLEX, current_scale, (255, 255, 255), thickness)

def camera_thread():
    """Thread untuk menampilkan video kamera"""
    global current_finger_count, current_message
    
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("ERROR: Kamera tidak terdeteksi!")
        return
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hands.process(rgb)
        
        finger_count = 0
        
        if result.multi_hand_landmarks:
            for hand_landmarks in result.multi_hand_landmarks:
                mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                finger_count = count_fingers(hand_landmarks)
        
        current_finger_count = finger_count
        current_message = get_message(finger_count)
        
        # Tampilkan info di video
        cv2.putText(frame, f"Jari: {finger_count}", (20, 50), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        
        if current_message:
            cv2.putText(frame, current_message, (20, 100), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        cv2.putText(frame, "1:HALO 2:APA KABAR 3:NGAPAIN 4:JAGA KES 5:BYE", (20, 430), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        
        cv2.imshow("WINDOW 1 - KAMERA", frame)
        
        if cv2.waitKey(1) == 27:
            break
    
    cap.release()
    cv2.destroyAllWindows()

def text_window():
    """Window terpisah untuk tulisan putih dengan background hitam dan efek"""
    global current_finger_count, current_message
    
    window_width = 800
    window_height = 500
    frame_count = 0
    
    print("=" * 50)
    print("PROGRAM GESTUR TANGAN")
    print("=" * 50)
    print("1 jari -> HALO")
    print("2 jari -> APA KABAR")
    print("3 jari -> NGAPAIN AJA")
    print("4 jari -> JAGA KESEHATAN")
    print("5 jari -> BYE BYE")
    print("=" * 50)
    print("Window 2: Tulisan putih background hitam")
    print("Efek: Shadow, Outline, Glow, dan Pulse")
    print("Tekan ESC untuk keluar")
    print("=" * 50)
    
    while True:
        # Background hitam polos
        img = np.zeros((window_height, window_width, 3), dtype=np.uint8)
        
        # Tambah border putih tipis
        cv2.rectangle(img, (10, 10), (window_width - 10, window_height - 10), (100, 100, 100), 1)
        
        # Judul
        cv2.putText(img, "HASIL DETEKSI GESTUR TANGAN", (180, 60), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (150, 150, 150), 1)
        
        # Garis pemisah
        cv2.line(img, (150, 80), (650, 80), (100, 100, 100), 1)
        
        # Kotak untuk area pesan
        cv2.rectangle(img, (100, 120), (700, 400), (50, 50, 50), 2)
        cv2.rectangle(img, (102, 122), (698, 398), (30, 30, 30), -1)
        
        # Tampilkan jumlah jari (dengan efek)
        if current_finger_count > 0:
            jari_text = f"JUMLAH JARI : {current_finger_count}"
            draw_text_with_effects(img, jari_text, 250, 180, 1.0, 2, 3)
        else:
            draw_text_with_effects(img, "TIDAK ADA TANGAN", 250, 180, 1.0, 2, 3)
        
        # Animasi pulse untuk frame count
        pulse = (frame_count % 60) / 30.0  # 0 - 2
        if pulse > 1:
            pulse = 2 - pulse
        
        # Tampilkan pesan utama dengan efek GLOW + PULSE
        if current_message:
            # Posisi center
            text_x = 400 - (len(current_message) * 25)
            text_y = 300
            
            # Efek glow berdenyut
            glow_intensity = int(100 + (100 * pulse))
            
            # Multiple layer glow
            for i in range(15, 0, -1):
                alpha = i / 15
                glow_color = (int(255 * alpha * pulse * 0.8), 
                             int(255 * alpha * pulse * 0.8), 
                             int(255 * alpha * pulse * 0.8))
                cv2.putText(img, current_message, (text_x - i, text_y), 
                            cv2.FONT_HERSHEY_SIMPLEX, 2.5, glow_color, 4)
                cv2.putText(img, current_message, (text_x + i, text_y), 
                            cv2.FONT_HERSHEY_SIMPLEX, 2.5, glow_color, 4)
                cv2.putText(img, current_message, (text_x, text_y - i), 
                            cv2.FONT_HERSHEY_SIMPLEX, 2.5, glow_color, 4)
                cv2.putText(img, current_message, (text_x, text_y + i), 
                            cv2.FONT_HERSHEY_SIMPLEX, 2.5, glow_color, 4)
            
            # Outline tebal
            cv2.putText(img, current_message, (text_x - 3, text_y - 3), 
                        cv2.FONT_HERSHEY_SIMPLEX, 2.5, (0, 0, 0), 6)
            cv2.putText(img, current_message, (text_x - 3, text_y + 3), 
                        cv2.FONT_HERSHEY_SIMPLEX, 2.5, (0, 0, 0), 6)
            cv2.putText(img, current_message, (text_x + 3, text_y - 3), 
                        cv2.FONT_HERSHEY_SIMPLEX, 2.5, (0, 0, 0), 6)
            cv2.putText(img, current_message, (text_x + 3, text_y + 3), 
                        cv2.FONT_HERSHEY_SIMPLEX, 2.5, (0, 0, 0), 6)
            
            # Shadow
            cv2.putText(img, current_message, (text_x + 5, text_y + 5), 
                        cv2.FONT_HERSHEY_SIMPLEX, 2.5, (0, 0, 0), 4)
            
            # Teks utama putih
            cv2.putText(img, current_message, (text_x, text_y), 
                        cv2.FONT_HERSHEY_SIMPLEX, 2.5, (255, 255, 255), 4)
        else:
            # Jika tidak ada gestur
            draw_text_with_effects(img, "ANGKAT JARI ANDA", 230, 300, 1.5, 2, 3)
        
        # Petunjuk di bawah
        cv2.putText(img, "GESTUR:", (150, 440), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
        cv2.putText(img, "1=HALO", (250, 440), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(img, "2=APA KABAR", (350, 440), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(img, "3=NGAPAIN", (480, 440), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(img, "4=JAGA KES", (600, 440), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(img, "5=BYE BYE", (150, 470), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        cv2.putText(img, "TEKAN ESC UNTUK KELUAR", (300, 490), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (100, 100, 100), 1)
        
        cv2.imshow("WINDOW 2 - TULISAN", img)
        
        frame_count += 1
        if cv2.waitKey(1) == 27:
            break
    
    cv2.destroyAllWindows()

# ========== MAIN PROGRAM ==========
import threading

# Jalankan camera thread
cam_thread = threading.Thread(target=camera_thread)
cam_thread.daemon = True
cam_thread.start()

# Jalankan text window (main thread)
text_window()
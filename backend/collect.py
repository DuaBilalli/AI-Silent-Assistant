import cv2

cap = cv2.VideoCapture(0)
# VideoCapture() lidhet me kameren, parametri 0 - kamera e pare

if not cap.isOpened():
    print("Kamera nuk u hap\n")
    exit()

while True:
    ok, frame = cap.read()
    # kamera eshte shume foto, ok - nese u lexua me sukses, frame - vet fotoja
    if not ok:
        break

    frame = cv2.flip(frame, 1)
    # mos me pas problem psh dora e djathte ose e majte

    cv2.imshow("Collect", frame)
    # Collect - titulli i dritares

    key = cv2.waitKey(1) & 0xFF
    if key == 27:
        break
    # pret 1 milisekond per tast(per me hap dritaren) kthen kodin e tastit,nese asgje su shtyp -1
    #  me 27 perdoret esc

cap.release() # e liron kameren te perdorin programet tjera
cv2.destroyAllWindows() # mbyll dritaren
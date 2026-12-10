import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import os
import sys
import json
import math
import random
import shutil
from uuid import uuid4

# 1. Dosyalar ve kayıtlı anılar
klasor = os.path.dirname(sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__))
kaynak = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
kayit = os.path.join(klasor, "anilar.json")
fotograflar = os.path.join(klasor, "fotograflar")
os.makedirs(fotograflar, exist_ok=True)
anilar = []
if os.path.exists(kayit):
    with open(kayit, encoding="utf-8") as dosya:
        anilar = json.load(dosya)

# 2. Tam ekran ve renkler
pencere = tk.Tk()
pencere.title("Anı Kavanozum")
simge = os.path.join(kaynak, "kavanoz.ico")
if os.name == "nt" and os.path.exists(simge):
    pencere.iconbitmap(simge)
pencere.attributes("-fullscreen", True)
pencere.bind("<Escape>", lambda e: pencere.attributes("-fullscreen", False))
pencere.bind("<F11>", lambda e: pencere.attributes("-fullscreen",
             not pencere.attributes("-fullscreen")))
pencere.geometry("900x650")
tuval = tk.Canvas(pencere, bg="#F8DFE7", highlightthickness=0)
tuval.pack(fill="both", expand=True)
renkler = ["#F4B8CE", "#F9E5AC", "#D6C4EA", "#C6DFCB", "#C6DDEC"]
golgeler = ["#D99DB5", "#D5BE80", "#B7A0D0", "#9FBEAA", "#9BBCCD"]
pembe, yazi_rengi, krem = "#F8DFE7", "#86536B", "#FFF9EF"
aci, fare_x = 0, 0
sallanma, kapak_acik, cikan = 0, False, None
ucus, mesgul = 0, False
olcek, sol, ust = 1, 0, 0
arka_plan = None
arka_yolu = os.path.join(kaynak, "arka_plan.jpg")
arka_resim = Image.open(arka_yolu) if os.path.exists(arka_yolu) else None

# 3. Çizim yardımcıları: 900x650 tasarımı ekrana uyarlar
def koordinat(liste):
    sonuc = []
    for x, y in zip(liste[::2], liste[1::2]):
        sonuc.extend([sol + x * olcek, ust + y * olcek])
    return sonuc

def sekil(tur, liste, **ayar):
    return tur(*koordinat(liste), **ayar)

def yazi(x, y, metin, boyut):
    sekil(tuval.create_text, [x, y], text=metin,
          font=("Georgia", max(1, int(boyut * olcek))), fill=yazi_rengi)

def kagit_ciz(x, y, renk, egim, b):
    h = b * 0.55
    golge = golgeler[renkler.index(renk)]
    # Kartın köşelerini eğimine göre hesapla
    def koseler(noktalar):
        sonuc = []
        for px, py in noktalar:
            sonuc.extend([x + px*math.cos(egim) - py*math.sin(egim),
                          y + px*math.sin(egim) + py*math.cos(egim)])
        return sonuc
    katmanlar = [
        ([(-b,-h),(b,-h),(b,h),(-b,h)], golge),
        ([(-b+2,-h+3),(b-2,-h+3),(b-2,h-2),(-b+2,h-2)], krem),
        ([(-b,-h-4),(b,-h-4),(b-4,h-6),(-b,h-6)], renk)
    ]
    for noktalar, dolgu in katmanlar:
        sekil(tuval.create_polygon, koseler(noktalar),
              fill=dolgu, outline=golge, joinstyle="round")
    sekil(tuval.create_line, koseler([(-b+4,-h-1),(b-5,-h-1)]),
          fill="white", width=max(1, 2*olcek), capstyle="round")

# 4. Kavanoz ve içindeki anıları çiz
def ciz():
    tuval.delete("cizim")
    # Arka plan ve butonlar dışında çizimleri yenile
    onceki = set(tuval.find_all())
    x = sallanma
    yazi(450, 55, "Anı Kavanozum ♡", 32)
    yazi(450, 100, "Küçük anılar, büyük mutluluklar...", 13)
    govde = [365,180,535,180,535,210,590,250,590,435,
             565,465,335,465,310,435,310,250,365,210]
    govde = [v+x if i%2==0 else v for i,v in enumerate(govde)]
    sekil(tuval.create_polygon, govde, smooth=True,
          fill="#E9F3F4", outline="#9DBDC5", width=3*olcek)
    # Önce arkadaki post-itleri çiz
    sirali = []
    for i, ani in enumerate(anilar):
        if i == cikan:
            continue
        kat = i // 8
        a = math.radians((i%8)*45 + kat*20 + aci)
        sirali.append((math.sin(a), i, a))
    sirali.sort()
    for derinlik, i, a in sirali:
        ani = anilar[i]
        px = 450 + x + math.cos(a)*ani["uzaklik"]
        py = 430 - (i//8)*25 + derinlik*5
        kagit_ciz(px, py, ani["renk"],
                  math.radians(ani["egim"]), 21+derinlik*3)
    for px, kalinlik in [(330,8), (570,4)]:
        sekil(tuval.create_line, [px+x,270,px+x,410],
              fill="white", width=kalinlik*olcek, capstyle="round")
    # Kapak animasyon sırasında yana açılır
    kx = x + (105 if kapak_acik else 0)
    ky = -20 if kapak_acik else 0
    sekil(tuval.create_rectangle, [350+kx,150+ky,550+kx,190+ky],
          fill="#DDAFC6", outline="#B98CA3", width=2*olcek)
    sekil(tuval.create_oval, [350+kx,140+ky,550+kx,160+ky],
          fill="#F2D1E0", outline="#B98CA3")
    for px in range(365,550,15):
        sekil(tuval.create_line, [px+kx,163+ky,px+kx,185+ky],
              fill="#B98CA3", width=2*olcek)
    if cikan is not None and kapak_acik:
        kagit_ciz(450, 300-ucus, anilar[cikan]["renk"], 0, 26)
    yazi(450, 495, f"{len(anilar)} anı biriktirildi", 13)
    for nesne in tuval.find_all():
        if nesne not in onceki:
            tuval.addtag_withtag("cizim", nesne)
    tuval.tag_raise("buton")

def boyutlandir(event):
    global olcek, sol, ust, arka_plan
    w, h = event.width, event.height
    if w < 2 or h < 2:
        return
    olcek = min(w/900, h/650)
    sol, ust = (w-900*olcek)/2, (h-650*olcek)/2
    tuval.delete("arka")
    if arka_resim:
        arka_plan = ImageTk.PhotoImage(arka_resim.resize((w,h)), master=pencere)
        tuval.create_image(0,0,image=arka_plan,anchor="nw",tags="arka")
        tuval.tag_lower("arka")
    for nesne, x in [(buton1_id,310),(buton2_id,590)]:
        tuval.coords(nesne, *koordinat([x,565]))
    for b in (buton1,buton2):
        b.config(font=("Georgia",max(10,int(15*olcek))))
    ciz()

def fare_bas(event):
    global fare_x
    fare_x = event.x

def dondur(event):
    global aci, fare_x
    if not mesgul:
        aci = (aci + (event.x-fare_x)/olcek) % 360
        fare_x = event.x
        ciz()

# 5. Ortak pencere ve butonlar
def yeni_pencere(baslik, renk, genislik=480, yukseklik=620):
    p = tk.Toplevel(pencere)
    p.title(baslik)
    p.configure(bg=renk)
    p.geometry(f"{genislik}x{yukseklik}")
    p.transient(pencere)
    p.grab_set()
    return p

def etiket(p, metin, renk=pembe, boyut=12):
    return tk.Label(p,text=metin,bg=renk,fg=yazi_rengi,
                    font=("Georgia",boyut),wraplength=440)

def buton(p, metin, islem, renk="#E8B9CF"):
    return tk.Button(p,text=metin,command=islem,bg=renk,
                     fg=yazi_rengi,font=("Georgia",13),relief="flat",padx=18,pady=7)

# 6. Yeni anı ekleme ve kalıcı kayıt
def ani_ekle():
    if mesgul:
        return
    if len(anilar)>=50:
        messagebox.showinfo("Kavanoz dolu","En fazla 50 anı ekleyebilirsin.")
        return
    p = yeni_pencere("Yeni Bir Anı",pembe)
    etiket(p,"Yeni Bir Anı ♡",boyut=25).pack(pady=12)
    etiket(p,"Anının başlığı").pack()
    baslik = tk.Entry(p,width=42,font=("Georgia",12))
    baslik.pack(pady=6,ipady=5)
    etiket(p,"Tarih (isteğe bağlı)").pack()
    tarih = tk.Entry(p,width=42,font=("Georgia",12))
    tarih.pack(pady=6,ipady=5)
    etiket(p,"Anını yaz").pack()
    metin = tk.Text(p,width=40,height=7,font=("Georgia",12),wrap="word")
    metin.pack(pady=6)
    yol = tk.StringVar(master=p,value="")
    bilgi = etiket(p,"Henüz fotoğraf seçilmedi",boyut=10)
    bilgi.pack(pady=6)
    def fotograf_sec():
        secim = filedialog.askopenfilename(parent=p,filetypes=[("Fotoğraflar","*.jpg *.jpeg *.png")])
        if secim:
            yol.set(secim)
            bilgi.config(text=os.path.basename(secim))
    buton(p,"＋ Fotoğraf Seç",fotograf_sec,"#F8EAC9").pack()

    def kaydet():
        icerik = metin.get("1.0","end").strip()
        if not icerik and not yol.get():
            messagebox.showwarning("Boş anı","Yazı yaz veya fotoğraf seç.",parent=p)
            return
        ad = ""
        try:
            if yol.get():
                ad = uuid4().hex + os.path.splitext(yol.get())[1]
                shutil.copy2(yol.get(),os.path.join(fotograflar,ad))
            ani = {"baslik":baslik.get().strip() or "İsimsiz Anı",
                   "tarih":tarih.get().strip(),"metin":icerik,"fotograf":ad,
                   "renk":random.choice(renkler),"egim":random.randint(-25,25),
                   "uzaklik":random.randint(90,105)}
            # Önce geçici dosyaya kaydet, sonra asıl dosyayı güncelle
            with open(kayit+".tmp","w",encoding="utf-8") as dosya:
                json.dump(anilar+[ani],dosya,ensure_ascii=False,indent=4)
            os.replace(kayit+".tmp",kayit)
        except OSError:
            messagebox.showerror("Kayıt hatası","Anı kaydedilemedi.",parent=p)
            return
        anilar.append(ani)
        p.destroy()
        ciz()
    buton(p,"♡ Anıyı Kavanoza Ekle",kaydet).pack(pady=18)

# 7. Seçilen anıyı göster ve geri koy
def geri_koy():
    global cikan, mesgul, kapak_acik
    cikan, mesgul, kapak_acik = None, False, False
    buton1.config(state="normal")
    buton2.config(state="normal")
    ciz()

def aniyi_goster():
    global kapak_acik
    kapak_acik = False
    ciz()
    ani = anilar[cikan]
    renk = ani["renk"]
    p = yeni_pencere("Kavanozdan Bir Anı",renk,520,650)
    etiket(p,"Kavanozdan Bir Anı ♡",renk,21).pack(pady=12)
    etiket(p,ani["baslik"],renk,18).pack()
    if ani["tarih"]:
        etiket(p,ani["tarih"],renk).pack(pady=5)
    if ani["fotograf"]:
        try:
            with Image.open(os.path.join(fotograflar,ani["fotograf"])) as resim:
                resim.thumbnail((350,230))
                foto = ImageTk.PhotoImage(resim,master=p)
            l = tk.Label(p,image=foto,bg=krem,padx=7,pady=7)
            l.image = foto
            l.pack(pady=8)
        except OSError:
            etiket(p,"Fotoğraf açılamadı.",renk).pack()
    if ani["metin"]:
        t = tk.Text(p,width=38,height=5,wrap="word",bg=krem,font=("Georgia",13))
        t.insert("1.0",ani["metin"])
        t.config(state="disabled")
        t.pack(pady=10)
    def kapat():
        p.destroy()
        geri_koy()
    buton(p,"♡ Kavanoza Geri Koy",kapat,krem).pack(side="bottom",pady=16)
    p.protocol("WM_DELETE_WINDOW",kapat)

# 8. Sallanma ve rastgele anı çekme
def salla(adim=0):
    global sallanma, aci, cikan, kapak_acik, ucus
    if adim<24:
        sallanma = math.sin(adim*0.8)*22
        aci = (aci+12)%360
        ciz()
        pencere.after(45,lambda:salla(adim+1))
    elif adim==24:
        sallanma = 0
        cikan = random.randrange(len(anilar))
        kapak_acik, ucus = True, 0
        ciz()
        pencere.after(30,lambda:salla(adim+1))
    elif adim<45:
        ucus += 8
        ciz()
        pencere.after(30,lambda:salla(adim+1))
    else:
        aniyi_goster()

def anilara_bak():
    global mesgul
    if mesgul:
        return
    if not anilar:
        messagebox.showinfo("Kavanoz boş","Önce bir anı eklemelisin.")
        return
    mesgul = True
    buton1.config(state="disabled")
    buton2.config(state="disabled")
    salla()

# 9. Ana ekran butonları ve olaylar
buton1 = buton(pencere,"＋ Anı Ekle",ani_ekle)
buton2 = buton(pencere,"♡ Anılara Bak",anilara_bak,"#F8EAC9")
buton1_id = tuval.create_window(310,565,window=buton1,tags="buton")
buton2_id = tuval.create_window(590,565,window=buton2,tags="buton")
tuval.bind("<Configure>",boyutlandir)
tuval.bind("<Button-1>",fare_bas)
tuval.bind("<B1-Motion>",dondur)
pencere.mainloop()

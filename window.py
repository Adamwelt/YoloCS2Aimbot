from customtkinter import * # type: ignore
import winreg
import files
from time import sleep

def start():
    global coniform_text, app, reg_path
    coniform_text = "By clicking the “Agree” button, you confirm that this software is provided strictly for educational and research purposes only. You acknowledge that you are solely responsible for how you choose to use it and that any misuse, including but not limited to activities that violate the Terms of Service or End User License Agreement of any game or platform, is entirely at your own risk. This includes, without limitation, the use of the software in connection with Counter-Strike 2. You understand that unauthorized use may result in consequences such as account suspension, permanent bans, or other enforcement actions taken by the respective service provider. You further agree that the developer assumes no liability for any damages, losses, penalties, or other consequences arising from the use or misuse of this software. If you do not agree to these terms, you must not use or access the software."
    app = CTk() # type: ignore
    app.title("CS2AiCheat")
    app.geometry("500x450")
    set_appearance_mode("dark") # type: ignore
    app.configure(fg_color = "#0F1115")
    app.overrideredirect(0) #type: ignore
    reg_path = r"Software\CS2AiCheat"
    app.resizable(False, False)


def clear():
    for widget in app.winfo_children():
        widget.destroy()

def TermsWindow():
    #create titel
    titletextbox = CTkLabel(master=app, font=("Arial", 22, "bold"), text_color="white", text="Terms of Usage") #type: ignore
    titletextbox.pack(side="top", pady=10)

    #create a lable
    rulestextbox = CTkTextbox(master=app, font=("Arial", 16), fg_color="#0F1115", width=460, height=280, wrap="word") # type: ignore
    rulestextbox.insert("0.0", coniform_text)
    rulestextbox.configure(state="disabled")
    rulestextbox.pack(side="top", padx=5, pady=20)

    #create the button frame
    terms_button_frame = CTkFrame(master=app, fg_color="transparent") #type: ignore
    terms_button_frame.pack(pady = 10)

    #Create a button
    agree_button = CTkButton(master=terms_button_frame,width=120, text="Agree",corner_radius=15, fg_color="#00C2B8", hover_color="#00E0D3", text_color="#0F1115", command=accept_terms) # type: ignore
    agree_button.pack(padx=10, side="right")

    decline_button = CTkButton(master=terms_button_frame,width=120, text="Decline",corner_radius=15, fg_color="#D38B5E", hover_color="#FF4C4C", text_color="#0F1115", command=decline_term) # type: ignore
    decline_button.pack(padx=10, side="left")


def tutorial():
    mouse_sensitivity, name = files.game_setting()
    start_y = 240
    target_y = 50
    
    welcometitle = CTkLabel(master=app, font=("Arial", 25, "bold"), text_color="white", text=f"Welcome {name}!") #type: ignore
    welcometitle.place(relx = 0.5, y=start_y, anchor = "center")

    tutorial_card = CTkFrame(master = app, fg_color="#0F1115", corner_radius=15, width=440, height=260)
    tutorial_card.place(relx=0.5, y=110, anchor="n")
    tutorial_card.pack_propagate(False)

    importante_title = CTkLabel(master=tutorial_card, text="⚠️ Important Before You Start", font=("Arial", 20, "bold"), text_color="#0F1115")
    importante_title.pack(anchor="w", padx=20, pady=(15, 5))
    setattr(importante_title, "is_title", True)

    def createrow(parent, number, text):
        row = CTkFrame(parent, fg_color="transparent")
        row.pack(anchor="w", padx=20, pady=5)

        #blue circle
        circle = CTkFrame(master=row, width=30, height=30, corner_radius=15, fg_color="#0F1115")
        setattr(circle, "is_circle", True)
        circle.pack_propagate(False)
        circle.pack(side="left", padx=(0, 10))

        num_label = CTkLabel(master=circle, text=str(number), text_color="#0F1115", font=("Arial", 14, "bold"), fg_color="#0F1115")
        num_label.place(relx=0.5, rely=0.5, anchor="center")
        setattr(num_label, "circle_number", True)

        nofullscreentextlable = CTkLabel(master=row, text=text, font=("Arial", 16), text_color="#0F1115", justify="left")
        nofullscreentextlable.pack(side="left")
        
        return circle, nofullscreentextlable, num_label
    
    c1, t1, n1 = createrow(tutorial_card, 1, "Open CS2 Settings → Video → Video")
    c2, t2, n2 = createrow(tutorial_card, 2, "Set 'Display Mode' to Windowed or Borderless")
    c3, t3, n3 = createrow(tutorial_card, 3, "Enjoy the Cheat")

    done_button = CTkButton(master=app, width=140, text="Done", corner_radius=15, fg_color="#0F1115", hover_color="#0F1115", text_color="#0F1115", command=lambda: tutorial_done()) # type: ignore
    done_button.place(relx=0.5, y=400, anchor="center")


    def fadein(widgets, steps = 30, delay = 30):
        start_tcolor = [15, 17, 21]
        end_tcolor = [238, 238, 238]

        start_bcolor = [15, 17, 21]
        end_bcolor = [26, 29, 35]

        start_bluecolor = [15, 17, 21]
        end_bluecolor = [0, 194, 184]

        start_hcolor = [15, 17, 21]
        end_hcolor = [0, 224, 211]

        start_ycolor = [15, 17, 21]
        end_ycolor = [255, 209, 102]

        def step(i = 0):
            if i <= steps:
                ratio = (i / steps) ** 2
                
                r = int(start_tcolor[0] + (end_tcolor[0] - start_tcolor[0]) * ratio)
                g = int(start_tcolor[1] + (end_tcolor[1] - start_tcolor[1]) * ratio)
                b = int(start_tcolor[2] + (end_tcolor[2] - start_tcolor[2]) * ratio)
                
                br = int(start_bcolor[0] + (end_bcolor[0] - start_bcolor[0]) * ratio)
                bg = int(start_bcolor[1] + (end_bcolor[1] - start_bcolor[1]) * ratio)
                bb = int(start_bcolor[2] + (end_bcolor[2] - start_bcolor[2]) * ratio)

                hr = int(start_hcolor[0] + (end_hcolor[0] - start_hcolor[0]) * ratio)
                hg = int(start_hcolor[1] + (end_hcolor[1] - start_hcolor[1]) * ratio)
                hb = int(start_hcolor[2] + (end_hcolor[2] - start_hcolor[2]) * ratio)

                bluer = int(start_bluecolor[0] + (end_bluecolor[0] - start_bluecolor[0]) * ratio)
                blueg = int(start_bluecolor[1] + (end_bluecolor[1] - start_bluecolor[1]) * ratio)
                blueb = int(start_bluecolor[2] + (end_bluecolor[2] - start_bluecolor[2]) * ratio)

                yr = int(start_ycolor[0] + (end_ycolor[0] - start_ycolor[0]) * ratio)
                yg = int(start_ycolor[1] + (end_ycolor[1] - start_ycolor[1]) * ratio)
                yb = int(start_ycolor[2] + (end_ycolor[2] - start_ycolor[2]) * ratio)

                tcolor = f"#{r:02x}{g:02x}{b:02x}"
                bcolor = f"#{br:02x}{bg:02x}{bb:02x}"
                hcolor = f"#{hr:02x}{hg:02x}{hb:02x}"
                bluecolor = f"#{bluer:02x}{blueg:02x}{blueb:02x}"
                ycolor = f"#{yr:02x}{yg:02x}{yb:02x}"

                for w in widgets:
                    if isinstance(w, CTkLabel):
                        if hasattr(w, "is_title"):
                            w.configure(text_color=ycolor)
                        elif hasattr(w, "circle_number"):
                            w.configure(fg_color=bluecolor)
                        else:
                            w.configure(text_color=tcolor)

                    elif isinstance(w, CTkFrame):
                        if hasattr(w, "is_circle"):
                           w.configure(fg_color=bluecolor)
                        else:
                            w.configure(fg_color=bcolor)

                    elif isinstance(w, CTkButton):
                        w.configure(fg_color=bluecolor, hover_color=hcolor)

                app.after(delay, lambda: step(i + 1))

        step()


    def animation():
        nonlocal start_y, target_y
        if (start_y - target_y) > 1:
             start_y -= (start_y - target_y) * 0.05
             welcometitle.place_configure(y=int(start_y)) #type: ignore
             app.after(10, animation)
        else:
            welcometitle.place_configure(y = target_y)
            fadein([tutorial_card, importante_title, done_button, n1, n2, n3, t1, t2, t3, c1, c2, c3])

    animation()



def menu():
    pass



def accept_terms():
    key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, reg_path)
    winreg.SetValueEx(key, "TermsAccepted", 0, winreg.REG_DWORD, 1)
    winreg.CloseKey(key)
    clear()
    tutorial()

def tutorial_done():
    key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, reg_path)
    winreg.SetValueEx(key, "TutorialDone", 0, winreg.REG_DWORD, 1)
    winreg.CloseKey(key)
    clear()
    menu()

def decline_term():
    app.destroy()

def check_terms_acceptedandtutorialdone():
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, reg_path)
        value, regtype = winreg.QueryValueEx(key, "TermsAccepted")
        winreg.CloseKey(key)
        if value == 1:
            try:
                key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, reg_path)
                value, regtype = winreg.QueryValueEx(key, "TutorialDone")
                winreg.CloseKey(key)
                if value == 1:
                    menu()
                else:
                    tutorial()
            except:
                tutorial()
        else:
            TermsWindow()

    except(FileNotFoundError):
        TermsWindow()

if __name__ == "__main__":
    start()
    files.gamestateinfo()
    check_terms_acceptedandtutorialdone()
    app.mainloop() # type: ignore
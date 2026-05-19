import os, shutil
import json
import pygame
pygame.mixer.init()
import tkinter as tk
from tkinter import ttk
from tkinter import filedialog as fd
from tkinter.messagebox import showinfo, askokcancel, showwarning, askyesno


class SoundsFrame(ttk.Frame):
    def __init__(self, master, sounds):
        super().__init__(master)
        self.make_btns(sounds)

    def make_btns(self, sounds):
        #Destroy da widgets
        for widget in self.winfo_children():
            widget.destroy()

        # Makin rows n columns
        for i in range(self.rowsnum(sounds)):
            self.rowconfigure(i, weight=1)

        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        self.columnconfigure(2, weight=1)

        #Makin da butons
        for i, (sound, file) in enumerate(sounds.items()):    
            btn = ttk.Button(self, text=sound, command= lambda f=file: self.play(f))
            btn.grid(row=(i//3), column=(i%3), sticky='nsew', padx=5, pady=5)

    def rowsnum(self, sounds):
        rows = (len(sounds) // 3) + 1
        return rows

    def play(self, file):
        if pygame.mixer.get_busy():
            pygame.mixer.stop()
        else:
            path = os.path.join('sounds', file)
            sound = pygame.mixer.Sound(path)
            sound.play()


class Add(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.sounds = self.master.master.sounds
        self.selected_file = None

        self.title('Add a sound')
        self.geometry('400x200')
        self.resizable(False, False)

        self.rowconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)
        self.rowconfigure(2, weight=3)
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)

        options = {'sticky':'ew', 'padx':5, 'pady':5}
        
        self.name_label = ttk.Label(self, text='Name')
        self.name_label.grid(row=0, column=0)
        self.name_entry = ttk.Entry(self)
        self.name_entry.grid(row=0, column=1)
        self.sel_file_btn = ttk.Button(self, text='Select file', command=self.select_file)
        self.sel_file_btn.grid(row=1, column=0, columnspan=2)
        self.add_btn = ttk.Button(self, text='Add', command=self.add_sound) 
        self.add_btn.grid(row=2, column=0, **options)
        self.cancel_btn= ttk.Button(self, text='Cancel', command=self.destroy)
        self.cancel_btn.grid(row=2, column=1, **options)

    def select_file(self):

        filetypes = (
                ('MP3 file', '*.mp3'),
                ('WAV file', '*.wav'),
                ('All files', '*.*'))

        filename = fd.askopenfilename(
                title = 'Select File',
                initialdir = '~',
                filetypes = filetypes,
                parent = self)

        if filename:
            self.selected_file = filename
            showinfo(
                    title = 'File Selected',
                    message = f'\'{os.path.basename(filename)}\' was selected!',
                    parent = self)

        else:
            showwarning(
                    title = '!!!!!',
                    message = 'No file Selected',
                    parent = self)


        
    def add(self, name):
        self.sounds[name] = os.path.basename(self.selected_file)
        with open('sounds.json', 'w') as f:
            json.dump(self.sounds, f, indent=2)
        os.makedirs('sounds/', exist_ok=True)
        shutil.copy(self.selected_file, 'sounds/')
        self.selected_file = None
        self.master.master.sounds_frame.make_btns(self.sounds)
        self.destroy()
        showinfo(
                title = 'Sound added',
                message = f'Your sound was added to the soundboard.',
                parent = self)


    def add_sound(self):
        name = self.name_entry.get()

        if not self.selected_file:
            showwarning(
                   title = '!!!!!',
                   message = 'No file Selected',
                   parent = self)

        elif self.selected_file in self.sounds.values():
            answer = askyesno(
                   title = 'WAIT!',
                   message = 'There is already a sound with that file.\nDo you wanna replace it?',
                   parent = self)
            if answer:
                self.add(name)

        elif name in self.sounds:
            answer = askyesno(
                   title = 'WAIT!',
                   message = 'There is already a sound with that name.\nDo you wanna replace it?',
                   parent = self)
            if answer:
                self.add(name)

        elif not name:
            answer = askyesno(
                   title = 'WAIT!',
                   message = 'You din\'t write a name for your file.\nDo you wanna keep it like this?',
                   parent = self)
            if answer:
                self.add(name)

        else:
            self.add(name)


class Delete(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.sounds = self.master.master.sounds

        self.title('Delete a sound')
        self.geometry('400x200')
        self.resizable(False, False)

        self.rowconfigure(0, weight=3)
        self.rowconfigure(1, weight=1)
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)

        options = {'sticky':'ew', 'padx':5, 'pady':5}

        self.name_label = ttk.Label(self, text='Name')
        self.name_label.grid(row=0, column=0)
        self.name_entry = ttk.Entry(self)
        self.name_entry.grid(row=0, column=1)
        self.del_btn = ttk.Button(self, text='Delete', command=self.del_sound) 
        self.del_btn.grid(row=1, column=0, **options)
        self.cancel_btn= ttk.Button(self, text='Cancel', command=self.destroy)
        self.cancel_btn.grid(row=1, column=1, **options)

    def del_sound(self):
        name = self.name_entry.get()
        if name in self.sounds:
            file = os.path.join('sounds', self.sounds[name])
            os.remove(file)
            del self.sounds[name]
            with open('sounds.json', 'w') as f:
                json.dump(self.sounds, f, indent=2)
            self.master.master.sounds_frame.make_btns(self.sounds)
            self.destroy()
            showinfo(
                    title = 'Sound deleted',
                    message = f'Your sound was deleted from the soundboard.',
                    parent = self)
        else:
            showwarning(
                   title = '!!!!!',
                   message = 'No sound with that name.',
                   parent = self)



class ButtonsFrame(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)

        self.rowconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)

        options = {'sticky':'ew', 'padx':5, 'pady':5, 'ipady':7}

        self.add_btn = ttk.Button(self, text='Add', command=self.add_sound)
        self.add_btn.grid(row=0, column=0, **options)
        self.del_btn = ttk.Button(self, text='Delete', command=self.del_sound)
        self.del_btn.grid(row=0, column=1, **options)
        self.exit_btn = ttk.Button(self, text='Exit', command=self.exit)
        self.exit_btn.grid(row=1, column=0, columnspan=2, **options)
        
    def add_sound(self):
        
        Add(self)

    def del_sound(self):
        
        Delete(self)

    def exit(self):
        
        answer = askokcancel(
                title = 'Exit',
                message = 'You are about to exit the app')

        if answer:
            self.master.destroy()


class App(tk.Tk):
    def __init__(self):
        super().__init__()

        self.sounds = self.load_sounds()

        self.title('SoundBoard 2.0')
        self.geometry('600x400')
 
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=6)
        self.rowconfigure(1, weight=1)

        self.sounds_frame = SoundsFrame(self, self.sounds)
        self.sounds_frame.grid(row=0, column=0, sticky='snew')
        ButtonsFrame(self).grid(row=1, column=0, sticky='snew')
    
    def load_sounds(self):
        if os.path.exists('sounds.json'):
            with open('sounds.json', 'r') as f:
                return json.load(f)
        return {}




if __name__ == '__main__':

    app = App()
    app.mainloop()


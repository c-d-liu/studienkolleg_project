# this script demonstrates the logic of the music game
import os
import random
import pygame
import time

class CHAR:
    def __init__(self, name:str, instr1:str, instr2:str, p:float):
        # init the character with name, two instruments and a probability of playing the first instrument
        self.name = name
        self.instr1 = instr1
        self.instr2 = instr2
        self.p = p
    
    def __str__(self):
        return f"{self.name} (Plays: {self.instr1} or {self.instr2} | Prob of {self.instr1}: {self.p:.2f})"
    
    def play_instrument(self):
        # randomly choose which instrument to play based on the probability p
        if random.random() < self.p:
            return play(self.instr1)
        else:
            return play(self.instr2)
        
def play(instrument:str):
    # simulate playing the instrument
    print(f"🎵 Playing {instrument}...")
    
    # Try to actually play the audio via pygame
    try:
        filenames = os.listdir('samples')
        matching_file = next((f for f in filenames if f.startswith(instrument) and f.endswith('.wav')), None)
        
        if matching_file:
            sound = pygame.mixer.Sound(f"samples/{matching_file}")
            sound.play()
            
            # --- THE FIX ---
            # Wait here in a tiny loop as long as the mixer is actively playing a sound
            while pygame.mixer.get_busy():
                time.sleep(0.01) # Check again every 0.01 seconds
                
    except FileNotFoundError:
        pass # If the folder or file doesn't exist, just fail gracefully and keep printing

def load_instruments_from_folder(folder:str):
    # load instruments from a given folder
    filenames = os.listdir(folder)
    instruments = [f.split('_')[0] for f in filenames if f.endswith('.wav')]
    # return a unique list so we don't get duplicates if there are multiple variations
    return list(set(instruments))

class STAGE:
    def __init__(self, characters:list):
        self.characters = characters
    
    def start(self):
        # start the stage and have each character play their instrument
        for char in self.characters:
            char.play_instrument()
    
    def add_character(self, char:CHAR):
        self.characters.append(char)
        
def start_game():
    # load instruments from the samples folder
    instruments = load_instruments_from_folder('samples')
    
    # create characters with random instruments and probabilities
    characters = []
    for i in range(5):
        instr1 = random.choice(instruments)
        instr2 = random.choice(instruments)
        p = random.uniform(0.1, 0.9) # Tweaked slightly so they rarely have a 100% chance or 0% chance
        char = CHAR(f"Character_{i+1}", instr1, instr2, p)
        characters.append(char)
    
    # create an empty stage
    stage = STAGE([])

    # --- THE NEW INTERACTIVE LOOP ---
    print("\n=== JAM SESSION: AUDITIONS ===")
    for i, char in enumerate(characters):
        print(f"[{i}] {char}")

    print("\nWho should perform? Enter the character number to add them to the stage.")
    print("Type 'start' when your band is ready!")

    while True:
        choice = input("\nAdd character (or 'start'): ").strip().lower()
        if choice == 'start':
            break
        
        try:
            index = int(choice)
            if 0 <= index < len(characters):
                selected_char = characters[index]
                if selected_char not in stage.characters:
                    stage.add_character(selected_char)
                    print(f" -> {selected_char.name} hops on the stage!")
                else:
                    print(" -> That character is already on the stage.")
            else:
                print("Invalid character number.")
        except ValueError:
            print("Please enter a valid number or 'start'.")

    # Start the show
    print("\n=== THE STAGE IS SET! ===")
    if not stage.characters:
        print("The stage is empty. Crickets chirp...")
        return

    print("The band starts playing...\n")
    stage.start()

    # Keep the program running for a few seconds so the pygame sounds have time to finish playing
    time.sleep(3)
    print("\nShow's over! The crowd goes wild!")

if __name__ == "__main__":
    # Initialize the pygame audio engine
    pygame.mixer.init()

    # Check if the folder exists and has files before trying to run the game
    if not os.path.exists('samples'):
        print("Creating 'samples' folder...")
        os.makedirs('samples')
        print("Please add some .wav files to the 'samples' folder and run this again!")
    else:
        wav_files = [f for f in os.listdir('samples') if f.endswith('.wav')]
        if len(wav_files) == 0:
            print("The 'samples' folder is empty. Please add some .wav files to play!")
        else:
            start_game()
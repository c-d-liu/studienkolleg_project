# this script demonstrates the logic of the music game
import os
import random
import pygame
import time

class CHAR:
    def __init__(self, name:str, instr1:str, instr2:str, p:float):
        self.name = name
        self.instr1 = instr1
        self.instr2 = instr2
        self.p = p
    
    def __str__(self):
        return f"{self.name} (Plays: {self.instr1} or {self.instr2} | Prob of {self.instr1}: {self.p:.2f})"
    
    def play_instrument(self):
        # We now return the result of play() so the stage knows whether to keep looping
        if random.random() < self.p:
            return play(self.instr1)
        else:
            return play(self.instr2)
    
    def demo(self):
        keep_playing = True
        while keep_playing:
            keep_playing = self.play_instrument()
        
def play(instrument:str):
    print(f"🎵 Playing {instrument}...")
    try:
        filenames = os.listdir('samples')
        matching_file = next((f for f in filenames if f.startswith(instrument) and f.endswith('.wav')), None)
        
        if matching_file:
            sound = pygame.mixer.Sound(f"samples/{matching_file}")
            # .play() automatically finds a free audio channel so sounds can overlap
            sound.play() 
            
            # --- THE NEW TIMING LOGIC ---
            # Wait exactly 500ms (0.5 seconds), while still listening for the Spacebar
            start_time = time.time()
            
            while time.time() - start_time < 0.5:
                # Check all inputs registered by the game window
                for event in pygame.event.get():
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_SPACE:
                            pygame.mixer.stop() # Cuts off ALL overlapping sounds
                            return False # Signal to stop the loop
                    elif event.type == pygame.QUIT:
                        pygame.mixer.stop()
                        return False
                        
                # Sleep a tiny amount so the while loop doesn't hog your CPU
                time.sleep(0.01) 
                
    except FileNotFoundError:
        pass
        
    return True # 500ms have passed! Keep looping!

def load_instruments_from_folder(folder:str):
    filenames = os.listdir(folder)
    instruments = [f.split('_')[0] for f in filenames if f.endswith('.wav')]
    return list(set(instruments))

def load_names(filepath:str):
    names = []
    with open(filepath, 'r') as f:
        for line in f:
            name = line.strip()
            if name:
                names.append(name)
    return names

def generate_random_name(names:list):
    n1 = random.choice(names)
    n2 = random.choice(names)
    n2 = n2.capitalize()  # Capitalize the second name
    return f"{n1+n2}"

class STAGE:
    def __init__(self, characters:list):
        self.characters = characters
        self.ready = False # The new READY flag
    
    def __str__(self):
        if not self.characters:
            return "The stage is empty."
        
        # Format the stage string so players know which number to remove
        lines = ["Currently on Stage:"]
        for i, char in enumerate(self.characters):
            lines.append(f"  [S{i+1}] {char.name}")
        return "\n".join(lines)
    
    def start(self):
        # Different messaging depending on the READY state
        if not self.ready:
            print("\n=== REHEARSAL ===")
            print(">>> CLICK THE POP-UP WINDOW AND PRESS 'SPACEBAR' TO STOP THE REHEARSAL <<<")
        else:
            print("\n=== THE FINAL SHOW ===")
            print(">>> CLICK THE POP-UP WINDOW AND PRESS 'SPACEBAR' TO END THE SHOW <<<")
        
        # Clear out any old key presses before starting, so it doesn't instantly skip
        pygame.event.clear() 
        
        keep_playing = True
        # The infinite loop
        while keep_playing:
            for char in self.characters:
                # char.play_instrument() passes up the True/False from play()
                keep_playing = char.play_instrument() 
                
                # If Spacebar was pressed, break out of the character loop
                if not keep_playing:
                    break
    
    def add_character(self, char:CHAR):
        self.characters.append(char)
    
    def remove_character(self, index:int):
        if 0 <= index < len(self.characters):
            removed = self.characters.pop(index)
            print(f" -> {removed.name} has left the stage.")
        else:
            print("Invalid stage index.")

def start_game():
    instruments = load_instruments_from_folder('samples')
    
    characters = []
    for i in range(5):
        instr1 = random.choice(instruments)
        instr2 = random.choice(instruments)
        p = random.uniform(0.1, 0.9)
        words = load_names('words.txt')
        name = generate_random_name(words)
        char = CHAR(name, instr1, instr2, p)
        characters.append(char)
    
    stage = STAGE([])

    # --- THE NEW BACKSTAGE MANAGER LOOP ---
    while not stage.ready:
        print("\n" + "="*40)
        print("         JAM SESSION: BACKSTAGE")
        print("="*40)
        
        print("Available Roster:")
        for i, char in enumerate(characters):
            print(f"  [A{i+1}] {char}")

        print("-" * 40)
        print(stage)
        print("-" * 40)
        
        print("Commands:")
        print("  add <num>    : Add character A1-A5 to stage (e.g. 'add 2')")
        print("  remove <num> : Remove character S1-Sn from stage (e.g. 'remove 1')")
        print("  demo <num>   : Play a demo of character A1-A5 (e.g. 'demo 3')")
        print("  play         : Rehearse the current band")
        print("  ready        : Lock in the band and play the final show!")

        choice = input("\nAction: ").strip().lower()
        parts = choice.split()
        if not parts:
            continue
            
        cmd = parts[0]

        if cmd == 'add' and len(parts) > 1:
            try:
                # User inputs 1-5, but arrays are 0-4
                idx = int(parts[1]) - 1 
                if 0 <= idx < len(characters):
                    # We no longer check if they are already on stage, allowing duplicates!
                    stage.add_character(characters[idx])
                    print(f" -> {characters[idx].name} hops on the stage!")
                else:
                    print("Invalid character number.")
            except ValueError:
                print("Usage: add <number>")

        elif cmd == 'remove' and len(parts) > 1:
            try:
                idx = int(parts[1]) - 1
                stage.remove_character(idx)
            except ValueError:
                print("Usage: remove <number>")

        elif cmd == 'demo' and len(parts) > 1:
            try:
                idx = int(parts[1]) - 1
                if 0 <= idx < len(characters):
                    print(f"🎵 Demo of {characters[idx].name}:")
                    characters[idx].demo()
                else:
                    print("Invalid character number.")
            except ValueError:
                print("Usage: demo <number>")

        elif cmd == 'play':
            if not stage.characters:
                print("The stage is empty! Add someone first.")
            else:
                stage.start() # Will play until spacebar is pressed, then loop back here

        elif cmd == 'ready':
            if not stage.characters:
                print("You can't perform with an empty stage!")
            else:
                stage.ready = True # Flip the flag!
                stage.start() # Plays the final show

        else:
            print("Unknown command. Try 'add 1', 'remove 1', 'play', or 'ready'.")

    # This only runs once the user types 'ready' and presses spacebar during the final show
    print("\nShow's over! The crowd goes wild!")
    pygame.quit() 

if __name__ == "__main__":
    # Initialize FULL Pygame (needed for the window and keyboard events)
    pygame.init()
    
    # Create a tiny hidden window to capture keyboard input
    screen = pygame.display.set_mode((400, 100))
    pygame.display.set_caption("Jam Session")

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
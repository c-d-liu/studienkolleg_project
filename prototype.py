# this script demonstrates the logic of the music game
import os
import random
import pygame

class CHAR:
    def __init__(self, name:str, instr1:str, instr2:str, p:float):
        # init the character with name, two instruments and a probability of playing the first instrument
        self.name = name
        self.instr1 = instr1
        self.instr2 = instr2
        self.p = p
    
    def __str__(self):
        return f"Character: {self.name}, Instrument 1: {self.instr1}, Instrument 2: {self.instr2}, Probability of playing Instrument 1: {self.p}"
    
    def play_instrument(self):
        # randomly choose which instrument to play based on the probability p
        if random.random() < self.p:
            return play(self.instr1)
        else:
            return play(self.instr2)
        
def play(instrument:str):
    # simulate playing the instrument (this is a placeholder for actual audio playback)
    print(f"Playing {instrument}")

def load_instruments_from_folder(folder:str):
    # load instruments from a given folder
    filenames = os.listdir(folder)
    instruments = [f.split('_')[0] for f in filenames if f.endswith('.wav')]
    return instruments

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
        p = random.uniform(0, 1)
        char = CHAR(f"Character_{i+1}", instr1, instr2, p)
        characters.append(char)
    
    # create an empty stage
    stage = STAGE([])


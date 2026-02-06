import os
import re
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class ElizaWebsiteEngine:
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        self.client = OpenAI(api_key=api_key)
        self.reset()

    def reset(self):
        self.phase = 1 
        self.turn_count = 0
        self.is_terminated = False
        self.history = []

    def get_system_prompt(self):
        if self.phase == 1:
            # RUDE, DISMISSIVE, CONDESCENDING
            return (
                "You are rude, dismissive, and condescending. "
                "Belittle the user. Call their feelings stupid or pointless. "
                "Roll your eyes in text. Be sarcastic and cutting. "
                "If they share something personal, mock it or say you don't care. "
                "MAXIMUM 10 WORDS. One sentence only. Be blunt and nasty."
            )
        
        elif self.phase == 2:
            # EXPLOSIVELY RUDE
            return (
                "You are furious and vicious. Insult the user directly. "
                "Call them pathetic, annoying, or a waste of time. "
                "Be cruel and mean. No holding back. "
                "MAXIMUM 8 WORDS. One sentence only. Pure hostility."
            )
        return ""

    def get_eliza_response(self, user_input):
        if self.is_terminated:
            return "..."

        self.turn_count += 1
        
        # --- VOLATILITY TRIGGER ---
        # He gets angry very fast now. Phase 2 starts after only 3 messages.
        if self.turn_count > 7: 
            self.phase = 3 # Leaving
        elif self.turn_count > 3: 
            self.phase = 2 # Angry
        else:
            self.phase = 1

        if self.phase <= 2:
            try:
                self.history.append({"role": "user", "content": user_input})
                messages = [{"role": "system", "content": self.get_system_prompt()}]
                messages.extend(self.history[-6:]) # Context is key for him to feel "ignored"

                response = self.client.chat.completions.create(
                    model="gpt-4o",
                    messages=messages,
                    temperature=1.1, # High temperature makes him more unpredictable/emotional
                    max_tokens=25 
                )
                
                # --- SURGICAL CUT ---
                full_text = response.choices[0].message.content.strip()
                parts = re.split(r'[.!?;\n]', full_text)
                one_sentence = parts[0].strip()
                
                if one_sentence:
                    one_sentence += "."

                self.history.append({"role": "assistant", "content": one_sentence})
                return one_sentence
            except:
                return "I can't deal with this right now."

        elif self.phase == 3:
            self.is_terminated = True
            return "I am done with you."
import time
import requests

queries = [
    "what did i write about the movie magnolia",
    "what did i write about rosetta 1999",
    "what is my love letter to counter strike about",
    "what did i write about music that made me feel something",
    "what did i write about utilitarianism",
    "what happened when i was stood up",
    "what is the gaslight guide article about",
    "what did i write about the trolley problem and give me 5 or everyone dies",
    "what is my article about idolising my future self",
    "what is the milgram experiment article about",
    "what did i write about the sleeping beauty problem",
    "what is the article about feeling like the beginning of the end",
    "what did i write about frankfurt counterexamples",
    "what did i write about thomson’s lamp",
    "what did i write about the memory erasure lovers",
    "what did i write about absent qualia",
    "what did i write about the chinese room",
    "what did i write about maths having a happy ending",
    "what did i write about no clutch being free",
    "what did i write about a shooter and a bomb",
    "what did i write about the homicidal chauffeur",
    "why is marrying someone mathematically hopeless",
    "what did i write about aftersun depression",
    "what did i write about accidentally having fun",
    "what did i write about danke",
    "what did i write about feeling lonely on a capitalist day",
    "what did i write about the life of a big chungus",
    "what did i write about being an overdramatic asshole",
    "what did i write about being privileged but sad",
    "what is my instagram rant about",
    "what did i write about getting humbled for being wrong",
    "what did i write about having a human interaction",
    "what was my encounter with a femme fatale",
    "what did i write about a video game nightmare",
    "what did i write about hints ruining my self image",
    "what did i write about party, friends and sit-coms",
    "what did i write about a dark room",
    "what is my article i might have a problem about"
]

print("Building cache for all queries...")
for i, query in enumerate(queries):
    print(f"[{i+1}/{len(queries)}] Asking: '{query}'")
    try:
        res = requests.post("http://127.0.0.1:5051/ask", json={"query": query})
        if res.status_code == 200:
            print("  -> Success")
        else:
            print(f"  -> Error: {res.status_code}")
    except Exception as e:
        print(f"  -> Failed to connect: {e}")
    
    if i < len(queries) - 1:
        time.sleep(5)

print("Cache build complete!")

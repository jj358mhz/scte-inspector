from threefive import Cue

sample = "/DAvAAAAAAAAAP/wFAUAAAABf+//CXVCAf4AUmXAAAAAAAAKAAhDVUVJAAAAAjeM7cA="

cue = Cue(sample)
cue.decode()
print(cue.json())

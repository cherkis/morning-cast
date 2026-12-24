import cast
for a,t in (("Robert Frost","Fire and Ice"),("Alfred Tennyson","The Eagle"),("Langston Hughes","The Negro Speaks of Rivers"),("Wilfred Owen","Anthem for Doomed Youth"),("Emily Brontë","No Coward Soul Is Mine"),("Percy Bysshe Shelley","Music, when Soft Voices Die"),("Gerard Manley Hopkins","The Windhover"),("Edgar Allan Poe","Alone")):
    p=cast.find_poem(a,t); print("==",t); print("\n".join((p or {"lines":["NONE"]})["lines"][:14]))

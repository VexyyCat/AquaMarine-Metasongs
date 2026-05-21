db = db.getSiblingDB('aquamarine');

db.createCollection("users");
db.createCollection("songs");
db.createCollection("searches");
db.createCollection("favorites");
db.createCollection("recommendations");

db.users.createIndex({ email: 1 }, { unique: true });
db.users.createIndex({ username: 1 }, { unique: true });
db.songs.createIndex({ title: "text", artist: "text", album: "text", genre: "text" });
db.searches.createIndex({ count: -1 });
db.searches.createIndex({ title: 1, artist: 1 }, { unique: true, sparse: true });
db.favorites.createIndex({ user_id: 1, song_id: 1 }, { unique: true });

db.searches.insertMany([
  { title: "Blinding Lights",   artist: "The Weeknd", album: "After Hours",          genre: "Pop",  query: "blinding lights",   count: 240, created_at: new Date(), updated_at: new Date() },
  { title: "Bohemian Rhapsody", artist: "Queen",      album: "A Night at the Opera", genre: "Rock", query: "bohemian rhapsody", count: 198, created_at: new Date(), updated_at: new Date() },
  { title: "Shape of You",      artist: "Ed Sheeran", album: "÷ (Divide)",           genre: "Pop",  query: "shape of you",      count: 175, created_at: new Date(), updated_at: new Date() },
]);

print("✓ AquaMarine DB inicializada");
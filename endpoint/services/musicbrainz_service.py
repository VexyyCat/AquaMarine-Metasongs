import musicbrainzngs

musicbrainzngs.set_useragent("AquaMarine", "1.0", "aquamarine@app.com")

def search_metadata(title: str, artist: str = "") -> dict:
    """Busca metadatos enriquecidos en MusicBrainz."""
    enriched = {}
    try:
        query = title
        if artist:
            query += f" artist:{artist}"

        result = musicbrainzngs.search_recordings(
            recording=title,
            artist=artist,
            limit=1
        )

        recordings = result.get("recording-list", [])
        if not recordings:
            return enriched

        rec = recordings[0]

        enriched["title"]  = rec.get("title", title)
        enriched["length"] = rec.get("length", "")

        # Artista
        artist_credits = rec.get("artist-credit", [])
        if artist_credits and isinstance(artist_credits[0], dict):
            enriched["artist"] = artist_credits[0].get("artist", {}).get("name", artist)

        # Álbum y año desde el primer release
        releases = rec.get("release-list", [])
        if releases:
            release = releases[0]
            enriched["album"] = release.get("title", "")
            enriched["year"]  = release.get("date", "")[:4] if release.get("date") else ""
            enriched["track"] = release.get("track", {}).get("number", "") if isinstance(release.get("track"), dict) else ""

            # País y sello discográfico si están disponibles
            enriched["country"] = release.get("country", "")

        # Géneros/tags
        tags = rec.get("tag-list", [])
        if tags:
            # Ordenar por count y tomar el primero
            tags_sorted = sorted(tags, key=lambda t: int(t.get("count", 0)), reverse=True)
            enriched["genre"] = tags_sorted[0].get("name", "").title() if tags_sorted else ""

        # ID de MusicBrainz para referencia
        enriched["musicbrainz_id"] = rec.get("id", "")

    except Exception as e:
        print(f"Error buscando en MusicBrainz: {e}")

    return enriched
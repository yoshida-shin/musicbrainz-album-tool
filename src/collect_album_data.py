import musicbrainzngs
import pandas as pd
import sys

def calc_total_length(release):
    total_length = 0
    
    for medium in release.get("medium-list",[]):
        for track in medium.get("track-list",[]):
            length = track.get("length")
            
            if length:
                total_length += int(length)
    minutes = total_length // 60000
    seconds = (total_length % 60000) // 1000
    
    return f"{minutes}:{seconds:02d}"

if len(sys.argv) > 1:
    input_file = sys.argv[1]
else:
    input_file = "../input/album_list.txt"

print("Input File: ",input_file)
rows = []

musicbrainzngs.set_useragent(
    "music-data-collector",
    "1.0",
    "135.yoshida@gmail.com"
)

albums = []

with open(input_file, "r", encoding="utf-8") as f:
    lines = f.readlines()
total = len(lines)

for i, line in enumerate(lines, 1):
    line = line.strip()
    
    if not line:
        continue
        
    artist, album = line.split(" - ", 1)
    print(f"[{i}/{total}] Processing: {artist} - {album}")
    
    # Artist、Albumで検索
    try:
        result = musicbrainzngs.search_release_groups(
            artist =artist,
            releasegroup=album,
            limit=1
        )
    except Exception as e:
        print("API error:", e)
        continue
    
    # release-listを取得
    rg = result["release-group-list"][0]
    rg_id=rg["id"]
    releases = musicbrainzngs.get_release_group_by_id(
        rg_id,
        includes = ["releases"]
    )
    release_list = releases["release-group"]["release-list"]
    
    # 古い順に並び替えて一番古いものを取得
    oldest = sorted(
        release_list,
        key=lambda r: r.get("date", "9999")
    )[0]
    
    # 年、国を取得
    year = oldest.get("date", "unknown")
    country = oldest.get("country", "unknown")
    
    # artists、labels、recordings、tags、mediaを検索
    release_id = oldest["id"]
    release_info = musicbrainzngs.get_release_by_id(
        release_id,
        includes=["artists", "labels", "recordings", "tags", "media", "release-groups"]
    )    
    release = release_info["release"]
    
    # labelを取得
    label = "unknown"
    if "label-info-list" in release:
        label_info = release["label-info-list"][0]
        
        if "label" in label_info:
            label = label_info["label"]["name"]
    
    # genre(tag)を取得
#    print(release.keys())
#    print(release["artist-credit"])
    genres = []
#    print(release.keys())    
    release_group = release.get("release-group", {})
    
    rg_id = release_group["id"]
    rg_info = musicbrainzngs.get_release_group_by_id(
        rg_id,
        includes=["tags"]
    )
        
#    print(rg_info["release-group"].keys())
    tags = rg_info["release-group"].get("tag-list",[])
    filtered = [
        tag for tag in tags
        if int(tag["count"]) >= 2
    ]
    tags_sorted = sorted(filtered, key=lambda x: int(x["count"]), reverse =True)
    top_tags = [tag["name"] for tag in tags_sorted[:3]]
    genres_str = ";".join(top_tags)
    
    # track数を取得
    trac_count = 0
    track_titles = []

    if "medium-list" in release:
        medium = release["medium-list"][0]
        if "track-count" in medium:
            track_count = medium["track-count"]

    for medium in release.get("medium-list",[]):
        for track in medium.get("track-list", []):
            recording =track.get("recording", {})
            title = recording.get("title")
            if title:
                track_titles.append(title)
    track_str = ";".join(track_titles)
    
    # 画面表示
#    print(
#        artist,
#        album,
#        year,
#        country,
#        label,
#        genres_str,
#        track_count,
#        track_str
#    )
    
    musicians = set()

    # AlbumArtistを取得
    for artistInRelease in release.get("artist-credit",[]):
        if isinstance(artistInRelease, dict):
            name = artistInRelease.get("artist", {})
            name = name.get("name",{})
#                print(f"\nname :{name}")

            if name:
                musicians.add(name)
            musicians_str = ";".join(musicians)

    total_time = calc_total_length(release)

    # 行を作成
    rows.append({
        "artist": artist,
        "album": album,
        "year": year,
        "country": country,
        "label": label,
        "genres": genres_str,
        "tracks": track_count,
        "album artist": musicians_str,
        "track_list": track_str,
        "total_length": total_time
    })
    
    # csv作成
    df = pd.DataFrame(rows)    
    df.to_csv(
        "../output/albums.csv",
        index=False,
        encoding="utf-8"
    )
        
print("Finished. CSV Saved.")
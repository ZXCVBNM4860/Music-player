# ui/local_player/utils.py

from typing import Optional

def fmt_time(seconds: float) -> str:
    minutes, secs = divmod(int(seconds), 60)
    return f"{minutes:02d}:{secs:02d}"


def read_bool(value, default=False) -> bool:
    if value is None:
        return default
    return str(value).lower() in ("1", "true", "yes", "on")


def read_int(value, default=0) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _core_title(local: dict) -> str:
    title = (local.get("title") or "").strip()
    artist = (local.get("artist") or "").strip()

    if not title:
        return ""

    for sep in (" - ", " – ", " — "):
        if sep not in title:
            continue
        left, right = title.split(sep, 1)
        left_l = left.strip().lower()
        artist_l = artist.lower()
        if not artist or left_l == artist_l or artist_l in left_l or left_l in artist_l:
            title = right.strip()
        break

    return title.lower()


def _score_values(song_artist: str, l_artist: str, l_full: str) -> int:
    score = 1000

    s_artist = (song_artist or "").lower().strip()

    if s_artist:
        if l_artist and s_artist == l_artist:
            score += 500
        elif l_artist and (s_artist in l_artist or l_artist in s_artist):
            score += 200
        elif s_artist in l_full:
            score += 300

    return score


class LocalMatchIndex:
    """按规范化标题分桶的本地曲库匹配索引。

    匹配的前提是规范化标题完全相等（见 _core_title），所以可以按标题建桶，
    把每次切歌的 O(曲库大小) 全量扫描降为一次字典查找。
    桶里只存 track 字典，歌手匹配只在极小的候选集合里计算。
    重建索引只在曲库列表被替换时发生（见 is_current）。
    """

    def __init__(self, tracks: Optional[list] = None):
        self._buckets = {}
        self._source = None
        self._size = 0
        if tracks is not None:
            self.build(tracks)

    def build(self, tracks: list) -> "LocalMatchIndex":
        buckets = {}

        for local in tracks:
            core = _core_title(local)
            if not core:
                continue
            bucket = buckets.get(core)
            if bucket is None:
                buckets[core] = [local]
            else:
                bucket.append(local)

        self._buckets = buckets
        self._source = tracks
        self._size = len(tracks)
        return self

    def is_current(self, tracks: list) -> bool:
        """索引是否仍对应该曲库。

        依赖曲库总是整体替换（scan/load_cache 都重新绑定 list），
        因此用对象身份 + 长度即可，不必每次切歌重建索引。
        """
        return self._source is tracks and self._size == len(tracks)

    def find(self, song_title: str, song_artist: str) -> Optional[str]:
        s_title = (song_title or "").lower().strip()
        if not s_title:
            return None

        candidates = self._buckets.get(s_title)
        if not candidates:
            return None

        best_score = -1
        best_path = None

        for local in candidates:
            score = _score_values(
                song_artist,
                (local.get("artist") or "").lower().strip(),
                (local.get("title") or "").lower().strip(),
            )
            if score > best_score:
                best_score = score
                best_path = local.get("path")
                if best_score >= 1500:
                    # 歌手完全一致已是最高分，无需再遍历同名候选
                    break

        return best_path if best_score > 0 else None


def find_local_match(song_title: str, song_artist: str, local_tracks: list) -> Optional[str]:
    """一次性匹配。需要重复匹配同一曲库时请复用 LocalMatchIndex，避免反复建桶。"""
    return LocalMatchIndex(local_tracks).find(song_title, song_artist)


def _cache_file_name(song_id: str, ext: str = "mp3") -> str:
    return f"netease_{song_id}.{ext}"
"""
Test cases for MusicBrainzAPI uses hardcoded ID for artist
 At the Gates
"""

import jsonpickle
from responses import RequestsMock, matchers

from music_brainz_api_micro import CoverResponse, MusicBrainzAPI

VERSION_STRING = "0.3.0"


def test_get_recording_cover(
    responses: RequestsMock,
):
    """
    Checking if a recording is a cover
    """
    _ = responses.add(
        method="GET",
        url="https://musicbrainztest.example.com/recording/f4946271-1064-4496-8b9a-674212a7d0fa",
        match=[
            matchers.header_matcher(
                {
                    "User-Agent": f"MusicBrainzAPI/{VERSION_STRING} (https://github.com/samuelshiels/MusicBrainzAPI)"
                }
            ),
            matchers.query_param_matcher({"inc": "aliases+work-rels+artist-credits"}),
        ],
        json={
            "title": "Oops, I Did It Again",
            "artist-credit": [{"name": "Children of Bodom"}],
            "relations": [
                {
                    "work": {
                        "id": "19862b40-6a25-3499-8b8c-2a647007d1bb",
                    },
                    "attributes": ["cover"],
                }
            ],
        },
        status=200,
    )
    mb = MusicBrainzAPI()
    mb.sleep_ms = 0
    mb.clear_cache()
    mb.use_cache = False
    mb.root_endpoint = "https://musicbrainztest.example.com/"
    recording_mbid = "f4946271-1064-4496-8b9a-674212a7d0fa"
    # recording_mbid = '23456'
    cover_response = mb.get_recording_cover(recording_mbid)
    assert isinstance(cover_response, CoverResponse)
    assert cover_response.cover_track_title == "Oops, I Did It Again"
    assert cover_response.cover_track_mbid == recording_mbid
    assert cover_response.cover_track_artist == "Children of Bodom"
    assert cover_response.original_work_mbid == "19862b40-6a25-3499-8b8c-2a647007d1bb"


def test_get_artist_by_mbid(responses: RequestsMock):
    """
    Run a simple call with one mbid, confirm it is the correct
    artist by checking type and sort-name
    """

    _ = responses.add(
        method="GET",
        url="https://musicbrainztest.example.com/artist/35f92c4a-69d0-4ed1-ab9e-05259db89d14",
        match=[
            matchers.header_matcher(
                {
                    "User-Agent": f"MusicBrainzAPI/{VERSION_STRING} (https://github.com/samuelshiels/MusicBrainzAPI)"
                }
            ),
            matchers.query_param_matcher({"inc": "aliases+release-groups"}),
        ],
        json={"type": "Group", "sort-name": "At the Gates"},
        status=200,
    )
    mb = MusicBrainzAPI()
    mb.clear_cache()
    mb.sleep_ms = 0
    mb.use_cache = False
    mb.root_endpoint = "https://musicbrainztest.example.com/"
    # mb.root_endpoint = "http://127.0.0.1:3000/"
    artist_mbid_list = ["35f92c4a-69d0-4ed1-ab9e-05259db89d14"]
    artist = mb.get_artist_by_mbid(artist_mbid_list[0])
    assert artist.error is False
    thawed = jsonpickle.decode(artist.response)
    assert thawed["type"] == "Group"
    assert thawed["sort-name"] == "At the Gates"


def test_get_release_titles_by_artist(responses: RequestsMock):
    mbid = "35f92c4a-69d0-4ed1-ab9e-05259db89d14"
    responses.add(
        method="GET",
        url=f"https://musicbrainztest.example.com/artist/{mbid}",
        match=[matchers.query_param_matcher({"inc": "aliases+release-groups"})],
        json={"release-groups": [{"title": "Demo A"}, {"title": "試聽 B"}]},
        status=200,
    )
    mb = MusicBrainzAPI(use_cache=False)
    mb.sleep_ms = 0
    mb.root_endpoint = "https://musicbrainztest.example.com/"

    assert mb.get_release_titles_by_artist(mbid) == ["Demo A", "試聽 B"]

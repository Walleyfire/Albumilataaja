from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock
import requests
from genre_lookup import GenreLookup,matched_genres


def song(**values):
    return SimpleNamespace(**(dict(name='Song',artists=['Artist'],album_name='Album',duration=200,genres=[] )|values))


def item(**values):
    return dict(kind='song',trackName='Song',artistName='Artist',collectionName='Album',trackTimeMillis=200000,primaryGenreName='Rock')|values


class Response:
    def __init__(self,results):self.results=results
    def __enter__(self):return self
    def __exit__(self,*args):pass
    def raise_for_status(self):pass
    def json(self):return {'results':self.results}


class GenreLookupTests(unittest.TestCase):
    def test_match_checks_title_artist_duration_and_preserves_remix_identity(self):
        for wrong in (dict(trackName='Song (Live)'),dict(artistName='Other Artist'),dict(trackTimeMillis=150000),dict(kind='music-video'),dict(primaryGenreName='')):
            self.assertEqual(matched_genres(song(),[item(**wrong)]),[])
        self.assertEqual(matched_genres(song(),[item()]),['Rock'])
        self.assertEqual(matched_genres(song(name='Song (Remix)'),[item()]),[])
        self.assertEqual(matched_genres(song(artists=['Beyoncé']),[item(artistName='Beyonce')]),['Rock'])
    def test_matching_album_is_preferred_and_otherwise_catalog_genres_are_combined(self):
        results=[item(collectionName='Other album',primaryGenreName='Pop'),item()]
        self.assertEqual(matched_genres(song(),results),['Rock'])
        self.assertEqual(matched_genres(song(album_name='Unknown'),results),['Pop','Rock'])
    def test_supplied_spotify_genres_do_not_make_external_requests(self):
        http=SimpleNamespace(get=Mock(side_effect=AssertionError('Unexpected request')))
        self.assertEqual(GenreLookup(http=http).resolve(song(genres=[' Rock ','rock'])),(['Rock'],'Spotify'))
        http.get.assert_not_called()
    def test_fallback_is_cached_on_disk_and_shared_between_parallel_tracks(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'cache.json';http=SimpleNamespace(get=Mock(return_value=Response([item()])))
            lookup=GenreLookup(path,http=http)
            with ThreadPoolExecutor(max_workers=5) as pool:results=list(pool.map(lambda _:lookup.resolve(song()),range(5)))
            self.assertEqual(results,[(['Rock'],'iTunes')]*5);self.assertEqual(http.get.call_count,1)
            self.assertEqual(GenreLookup(path,http=http).resolve(song()),(['Rock'],'iTunes'))
            self.assertEqual(http.get.call_count,1)
            self.assertEqual(http.get.call_args.kwargs['params']['country'],'FI')
    def test_missing_finland_result_uses_us_and_rate_limit(self):
        now=[0.];waits=[]
        def sleep(seconds):waits.append(seconds);now[0]+=seconds
        http=SimpleNamespace(get=Mock(side_effect=[Response([]),Response([item()])]))
        lookup=GenreLookup(http=http,clock=lambda:now[0],sleep=sleep)
        self.assertEqual(lookup.resolve(song()),(['Rock'],'iTunes'))
        self.assertEqual(waits,[3.2]);self.assertEqual(http.get.call_args.kwargs['params']['country'],'US')
    def test_network_failure_is_nonfatal_and_has_a_cooldown(self):
        http=SimpleNamespace(get=Mock(side_effect=requests.Timeout('offline')))
        lookup=GenreLookup(http=http)
        self.assertEqual(lookup.resolve(song()),([],'unavailable'))
        self.assertEqual(lookup.resolve(song(name='Other song')),([],'unavailable'))
        self.assertEqual(http.get.call_count,1)
    def test_missing_result_is_cached_but_retried_after_a_day(self):
        now=[100.];http=SimpleNamespace(get=Mock(return_value=Response([])))
        lookup=GenreLookup(http=http,sleep=lambda _:None,wall=lambda:now[0])
        self.assertEqual(lookup.resolve(song()),([],'missing'));self.assertEqual(lookup.resolve(song()),([],'missing'))
        self.assertEqual(http.get.call_count,2)
        now[0]+=86401
        lookup.resolve(song());self.assertEqual(http.get.call_count,4)


if __name__=='__main__':unittest.main()

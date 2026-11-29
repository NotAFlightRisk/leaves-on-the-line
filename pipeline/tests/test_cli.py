import sys

import sentry_sdk

from leaves.cli import main, newest


def staged(content, released='2026-11-05', period='2026-27-P05'):
    return {'period': period, 'released': released, 'content': content, 'sha256': content}


def test_the_newest_release_of_a_period_wins():
    best, clashes = newest([staged('a', '2026-10-01'), staged('b', '2026-11-05')])
    assert best['2026-27-P05']['content'] == 'b' and clashes == []


def test_identical_copies_of_one_release_are_fine():
    best, clashes = newest([staged('a'), staged('a')])
    assert list(best) == ['2026-27-P05'] and clashes == []


def test_two_different_files_claiming_one_release_are_refused():
    best, clashes = newest([staged('a'), staged('b')])
    assert best == {} and clashes == [
        '2026-27-P05: 2 different files all say they are the 2026-11-05 release'
    ]


def test_sentry_takes_the_options_it_starts_with(monkeypatch):
    monkeypatch.setenv('SENTRY_DSN', 'http://key@127.0.0.1:9/1')
    monkeypatch.delenv('LEAVES_DROP', raising=False)
    monkeypatch.setattr(sys, 'argv', ['leaves', 'update'])
    main()
    sentry_sdk.get_client().close()

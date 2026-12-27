"""The step in which the archive adapter took the reviewed words for five sentences.

The archive builds its own view of El Reno, Joplin and Blackwell from
research/archive-dossiers.json, from exhibit seed files and from sentences
written in atlas/archive.py. That view is called the projection of the event
here, and those three are the seeded events. The fifth El Reno recast edge
rewrote five sentences of the projection in the reviewed dossier, and the
adapter went on writing the older words. In this step the configuration file
and the code took the words of that edge.

Each of the three curated records names the projection it sits on, so each
names a new one. The El Reno record took it through a reviewed version, which
the seventh El Reno recast edge holds. The Joplin and Blackwell records took
it by a change of their adapter_sha256 field alone, with no promotion. Their
dossiers kept the older words, and the digest the configuration file had when
they were reviewed, until their next versions.

ADAPTER_WORDING records the step: the time of its review, the five phrases,
the digest of the configuration file before and after, and the digest of each
projection before and after. With the older words and the older digest of the
configuration file put back, a projection has the digest its curated record
named before. So the step changed those five sentences and that one digest.

That can be shown only while a curated record still names the projection this
step left. Later work moves a projection again, when it changes a seed file,
its entry of the configuration file, the record aliases or the archive code,
and the record then takes the new projection through a review of its own.
record_at_step tells the two apart. A record that names another projection has
to carry a review later than this step, and the tests of that review hold it
from there.

One later step moved every projection and no sentence of any. The archive
began to list the entry of each event in place of the whole configuration
file. The El Reno and Blackwell projections had not moved in between, so with
the whole file listed again they are the ones this step left, and these tests
go on holding them to it. Joplin had left the step before.

The ninth El Reno recast edge then reworded one note in the entry of that
event, and its projection moved with the note. Later still the archive took the
words of that edge for the sentence it writes on published intervals, and all
three projections moved. LIMITS_WORDING records that step. The El Reno dossier
held the sentence already, so its record took the new projection with no new
version. With the sentence put back first, Blackwell is held to the first step
as before. El Reno is too, with the note and the digest of its entry put back as
well.
"""
import copy
import json
from datetime import datetime
from pathlib import Path

from atlas.archive import digest, dossiers

ROOT = Path(__file__).resolve().parents[1]
CONFIG = 'research/archive-dossiers.json'
ADAPTER_WORDING = {
    # When the El Reno version of this step was reviewed. The history of that dossier records the same time.
    'reviewed_at': '2026-12-24T13:47:34.314649+00:00',
    # The configuration file, its digest before and its digest after.
    'config': (CONFIG,
               'fd176be458b5f7663cd11e20532b36bcc0cfc459ed46e94de15a20bf864512b4',
               '72dd3cbb7a0ec97e81fe1ba74bab92259d4e33d7eb41ed3bf9bcab0de2d441f0'),
    # Old wording and new wording, as the fifth El Reno recast edge names them. The first three stand in
    # the configuration file, and atlas/archive.py writes the second and the third as defaults as well.
    # The last two come from atlas/archive.py alone, which writes them around the position of a video
    # sample and around the number and the label of a radar frame.
    'recasts': (
        ('Section 2, printed pages 2658 to 2659; Figure 4 panels a to c, page 2664; Figure 9 panels a to c, '
         'page 2672; Figure 11 panels a to c, page 2677.',
         'Section 2, printed pages 2658 to 2659. Figure 4 panels a to c, page 2664. Figure 9 panels a to c, '
         'page 2672. Figure 11 panels a to c, page 2677.'),
        ('Attributed source text only; no registered point.',
         'Attributed source text only, with no registered point.'),
        ('Retained exhibit review; adapted without expanding inspection coverage.',
         'Retained exhibit review, adapted without expanding inspection coverage.'),
        (' seconds; paused sample, not an interval.',
         ' seconds, a paused sample and not an interval.'),
        ('GIF frame 151; wseNWRT_Reflectivity_20130531-230137_00.51.png',
         'GIF frame 151, wseNWRT_Reflectivity_20130531-230137_00.51.png'),
    ),
    # For each seeded event: the digest of its projection before the step and the digest after.
    'events': {
        'el-reno-2013': ('e489a6f3f20b7121d91f44fbeadbf1b489749dee1abfbd6abfd7d687fde4ab2b',
                         '5bb90b51750846418bf61d6cb0facfe4bfd581f2a0b1f32c108467130586652f'),
        'joplin-2011': ('1d53026636f7970d3954388a97dfaa9753ec7fc8b70c9f8606db332a9e770460',
                        '0cdae89f1f7483d1b2bdcc7abdd135dcb060fdf59e7fb1eddae33058fd2df289'),
        'blackwell-1955': ('51d56cb1f0c100423c8748081cd95e1be2da642ab1bbda16cf808777b9c9aed5',
                           '8dbba0c9834bb4c2f0def395e680a93c1b8dabacf30eed1e99e8a2f9686e0b5f'),
    },
    # The digest a projection has from there on, with its own entry listed and no sentence changed.
    'relisted': {
        'el-reno-2013': 'b82d1a0256b3daf92cf5c6bb5c498cca5c43e850c1fe3d3b46d3bd5bb7d1879c',
        'blackwell-1955': 'f09a3314d9f9773bba222193e43806825aee5632864668e281d85a57becb6f8a',
    },
    # The digest of a projection that later work moved, and what to put back to undo it: the sentence of
    # LIMITS_WORDING below and, for El Reno, the note the ninth edge reworded in the entry of the event and
    # the digest of the entry, each before and after.
    'reworded': {
        'el-reno-2013': (
            '950b6639220416e04647c46e81c550f17d1350cfed6568a677bc298e76f12486',
            (('No interval of historically registered visual appearance is published.',
              'No interval of visual appearance tied to a known time and camera position is published.'),
             ('No human review or independent registration claimed.',
              'No human review or independently established time and camera position is claimed.'),
             ('df0a65da702610a77409f090320638b7de513f423351f2fe60361836d9e91863',
              'ce760b8bd6f26a86c62e3d085db2e697864dbff2778befa260f44065d1455633'))),
        'blackwell-1955': (
            'dc9ce31f4d0f34726f473c4f302260be60a453707a3af6180fd9bcd6ff1e7669',
            (('No interval of historically registered visual appearance is published.',
              'No interval of visual appearance tied to a known time and camera position is published.'),)),
    },
}

# A later step: the archive took the words of the ninth El Reno edge for the sentence it writes on published
# intervals. For each seeded event it gives the digest of the projection before and after, and what else moved the
# projection in the same change. Only Joplin has more: one phrase of its chronology and the digest of that file.
# The time is that of the last review of the step, the one of the second Joplin version.
LIMITS_WORDING = {
    'reviewed_at': '2026-12-27T00:11:53.136506+00:00',
    'recast': ('No interval of historically registered visual appearance is published.',
               'No interval of visual appearance tied to a known time and camera position is published.'),
    'events': {
        'el-reno-2013': (
            '174a496e49282bc5ed66b8abc8d122dd4953010f42a6a6a88205821771176411',
            '950b6639220416e04647c46e81c550f17d1350cfed6568a677bc298e76f12486', ()),
        'joplin-2011': (
            'ee57c5fd91c3b7e8d4c6dfc0d0e8849c825bbf986b2cd875c82c409ea429c061',
            'a9bb51139f86a6bd3a5553c9caa31eb61ee6eedccd2479d7625891e98acc30c8',
            (('No polygon geometry is registered in this player.', 'No polygon geometry is drawn in this player.'),
             ('4f077ee754e3fe81bb0959f9d51bcbfe32c807505688b9045270dc4fc64f1d4e',
              '3cbf9e15b7b3c8e885e7b038363302c1569454d92d18c2951063c49b908aae9e'))),
        'blackwell-1955': (
            'f09a3314d9f9773bba222193e43806825aee5632864668e281d85a57becb6f8a',
            'dc9ce31f4d0f34726f473c4f302260be60a453707a3af6180fd9bcd6ff1e7669', ()),
    },
}


def put_back(value, pairs):
    """value with the new wording of each pair replaced by its old wording, in every string it holds."""
    if isinstance(value, dict):
        return {key: put_back(item, pairs) for key, item in value.items()}
    if isinstance(value, list):
        return [put_back(item, pairs) for item in value]
    if isinstance(value, str):
        for old, new in pairs:
            value = value.replace(new, old)
    return value


def listing_the_whole_file(projection):
    """projection with the whole configuration file, as this step left it, in place of the entry it lists.

    A note a later edge reworded in that entry is put back first.
    """
    config, _, digest_after = ADAPTER_WORDING['config']
    _, later = ADAPTER_WORDING['reworded'].get(projection['id'], (None, ()))
    listed, part = put_back(copy.deepcopy(projection), later), config + '#' + projection['id']
    listed['provenance']['inputs'] = dict(
        (config, digest_after) if name == part else (name, value)
        for name, value in listed['provenance']['inputs'].items())
    return listed


def with_older_adapter_words(value):
    """value with the five sentences in the words the adapter wrote before this step."""
    return put_back(value, ADAPTER_WORDING['recasts'])


def review_time(stamp):
    """The time a review records, as a value that orders."""
    return datetime.fromisoformat(stamp.replace('Z', '+00:00'))


def record_at_step(case, event, root=ROOT, wording=ADAPTER_WORDING):
    """Whether the curated record of event still names the projection the adapter step left.

    It fails for a record that names another projection and carries no review
    later than the step, because nothing would then account for the move.
    """
    record = json.loads((root / 'research/archive-curated' / (event + '.json')).read_bytes())
    reworded, _ = wording['reworded'].get(event, (None, ()))
    if record['adapter_sha256'] in (wording['events'][event][1], wording['relisted'].get(event), reworded):
        return True
    reviewed, step = review_time(record['review']['reviewed_at']), review_time(wording['reviewed_at'])
    case.assertGreater(reviewed, step, 'A record that left the adapter step was reviewed after it: ' + event)
    return False


def projection_before(case, event, root=ROOT, wording=ADAPTER_WORDING):
    """Return two projections of event: the one the adapter step left and the one before it.

    It is for an event whose record is still at the step. It fails unless the
    projection of today, listing the whole configuration file and with a note
    reworded since put back, has the digest the adapter step left, and unless
    that projection with the older words and the older digest of the file has
    the digest the curated record named before.
    """
    today = next(doc for doc in dossiers(root, include_curated=False) if doc['id'] == event)
    today = listing_the_whole_file(today)
    before, after = wording['events'][event]
    case.assertEqual(digest(today), after, 'The projection is the one the adapter step left: ' + event)
    older = put_back(today, tuple(wording['recasts']) + (tuple(wording['config'][1:]),))
    case.assertEqual(digest(older), before, 'The adapter step changed only the sentences it names: ' + event)
    return today, older

"""Copy to build.py in the project folder and fill one builder per scene (plain full-screen style).

Run:  python3 build.py stills s03      -> stills/ at the middle of every shot
      python3 build.py render s01 s02 ... -> scenes3/<sid>.mp4
Then: python3 finalize.py               -> out/IA_video.mp4 (set IA_VIDEO_OUT to rename)
"""
import sys
import engine_core as E
import plainstyle as P
from engine_core import BUILDERS, ORDER

ORDER[:] = ['s01', 's02', 's03', 's04', 's05', 's06', 's07', 's07b', 's08', 's09', 's10', 's11', 's12']

# Top-left labels. Plain words, sentence case, never "theme".
P.SCENE_LABEL.update({
    's01': 'Introduction', 's02': 'How the system works',
    's03': 'Analysis: <first impact>', 's04': 'Analysis: <first impact>',
    's05': 'Analysis: <second impact>', 's06': 'Analysis: <second impact>',
    's07': 'Analysis: <third impact>', 's07b': 'Weighing the evidence', 's08': 'Answer',
    's09': 'Emerging trends and future developments', 's10': 'Emerging trends and future developments',
    's11': 'Emerging trends and future developments', 's12': 'Closing insight',
})


def build_s01(S):
    S.add(0, P.title_card('<exact inquiry question>'))
    S.add(S.T('<phrase where the example starts>'), P.footage(), clip='<prepped clip name>')


def build_s03(S):
    # every shot is full screen; cut on sentence ends every 3-6 s; key each to a spoken phrase
    S.add(0, P.footage(), clip='<clip>')
    S.add(S.T('Source A') - 0.15, P.doc_page('docs/srcA_strip.png', stops=(0, 0.3), tag='Source A',
                                            caption='<Author (year)>, p. 1',
                                            hl=[(S.T('Source A') + 0.8, 80, 110, 1000, 70)]))
    S.add(S.T('<number phrase>'), P.chart('docs/srcA_chart.png', tag='Source A', caption='<Author (year)>, n = <N>'))
    S.add(S.T('<next sentence>'), P.footage(), clip='<clip>')


BUILDERS.update({'s01': build_s01, 's03': build_s03})

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'stills':
        for sid in sys.argv[2:]:
            S = E.make_scene(sid)
            E.render(sid, stills=[(s.t0 + s.t1) / 2 for s in S.shots])
    elif mode == 'render':
        for sid in sys.argv[2:]:
            E.render(sid)

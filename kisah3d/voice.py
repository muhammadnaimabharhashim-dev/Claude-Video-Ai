"""Neural Malay-ish voice: espeak-ng Malay phonemes -> Indonesian VITS model (Coqui)."""
import re, subprocess, os, warnings
warnings.filterwarnings('ignore')
D = os.environ.get('KISAH3D_VOICE', os.path.expanduser('~/kisah3d_voice'))
CHARS = set('abdefhijklmnoprstuwxzŋɔəɛɡɪɲʃʊʒʔˈ')
MAP = {'g': 'ɡ', 'ɑ': 'a', 'ɒ': 'ɔ', 'ɜ': 'ə', 'ʌ': 'a', 'ɾ': 'r', 'ɹ': 'r', 'ç': 'h', 'c': 'tʃ', 'ɟ': 'dʒ', 'y': 'j', 'æ': 'ɛ', 'ɐ': 'ə', 'q': 'k', 'ɣ': 'ɡ', 'v': 'f'}
# words/phrases espeak gets wrong -> IPA (lower-case keys)
SPECIAL = {
    'masya-allah, la quwwata illa billah': 'maʃaʔˈalah, la kuwwˈata ilˈa bilˈah',
    'assalamualaikum': 'asalˈamualˈaikum', 'waalaikumussalam': 'waʔalˈaikumusalˈam',
    'alhamdulillah': 'alhamdulilˈah', 'insya-allah': 'inʃaʔˈalah', 'subhanallah': 'subhanalˈah', 'astaghfirullah': 'astaɡfirulˈah',
    'masya-allah': 'maʃaʔˈalah', 'bismillah': 'bismilˈah', 'allahuakbar': 'alˈahuʔakbar', 'ya allah': 'ja alˈah',
}

def _ipa(txt):
    out = subprocess.run(['espeak-ng', '-v', 'ms', '-q', '--ipa', txt], capture_output=True, text=True).stdout
    out = ' '.join(out.split()); res = ''
    for ch in out:
        ch = MAP.get(ch, ch); res += ''.join(c for c in ch if c in CHARS or c == ' ')
    return res.strip()

def to_ipa(text):
    t = text.replace('*', '').replace('…', ',').replace('...', ',').replace('"', '').replace('“', '').replace('”', '')
    low = t.lower()
    for k in sorted(SPECIAL, key=len, reverse=True):
        i = low.find(k)
        if i >= 0:
            a, b = t[:i], t[i + len(k):]
            return ((to_ipa(a) + ' ') if a.strip() else '') + SPECIAL[k] + ((' ' + to_ipa(b)) if b.strip() else (b.strip() if b.strip() in '.,?!' else ''))
    parts = re.split(r'([,.?!:;])', t); out = ''
    for p in parts:
        if not p.strip(): continue
        if p in ',.?!:;': out = out.rstrip() + {':': ',', ';': ','}.get(p, p) + ' '
        else: out += _ipa(p) + ' '
    return re.sub(r'\s+', ' ', out).strip()

_syn = None
def synth():
    global _syn
    if _syn is None:
        from TTS.utils.synthesizer import Synthesizer
        cwd = os.getcwd(); os.chdir(D)
        _syn = Synthesizer(tts_checkpoint=f'{D}/checkpoint_1260000-inference.pth', tts_config_path=f'{D}/config.json',
                           tts_speakers_file=f'{D}/speakers.pth', use_cuda=False)
        os.chdir(cwd)
        _syn.tts_model.length_scale = 1.1
    return _syn

def say(text, speaker, path):
    s = synth(); wav = s.tts(to_ipa(text), speaker_name=speaker); s.save_wav(wav, path)

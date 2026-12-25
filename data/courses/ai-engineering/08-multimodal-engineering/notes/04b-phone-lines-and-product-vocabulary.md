---
title: 4b — Phone Lines and Product Vocabulary
summary: A phone line hands the recogniser narrow, compressed, sometimes missing audio, full of product names it has never heard. What reaches you, how to bias recognition safely, and when to read back.
order: 7
kind: reading
section: Notes
tier: practitioner
origin: synthesis
sources:
- ../references.md
- practice/phone_line_lab.py (every measured table)
- https://www.rfc-editor.org/rfc/rfc3261.txt
- https://www.rfc-editor.org/rfc/rfc3264.txt
- https://www.rfc-editor.org/rfc/rfc3550.txt
- https://www.rfc-editor.org/rfc/rfc3551.txt
- https://www.rfc-editor.org/rfc/rfc4733.txt
- https://arxiv.org/abs/1301.3605
- https://arxiv.org/abs/1907.04887
- https://www.isca-archive.org/interspeech_2019/zhao19d_interspeech.pdf
- https://arxiv.org/abs/1808.02480
- https://arxiv.org/abs/2202.09003
- https://arxiv.org/abs/2502.11572
- https://www.twilio.com/docs/voice/media-streams/websocket-messages
- https://www.twilio.com/docs/voice/answering-machine-detection
- https://docs.cloud.google.com/speech-to-text/docs/adaptation-model
- https://developers.deepgram.com/docs/keyterm
- https://learn.microsoft.com/en-us/azure/ai-services/speech-service/improve-accuracy-phrase-list
- https://learn.microsoft.com/en-us/previous-versions/office/developer/speech-technologies/ms873258%28v=msdn.10%29
- https://www.isca-archive.org/interspeech_2004/sagawa04_interspeech.html
- https://www.cincinnatichildrens.org/news/release/2006/5-verbal-order-errors
confidence: medium
cleaned: 2026-12-17
depth: core
depth_sections:
  Teaching the recogniser your products: deep
---

# 4b — Phone Lines and Product Vocabulary

> The demo ran on a laptop microphone. The customers are calling from a kitchen, on a phone, asking for products the recogniser has never heard of.

A chef rings a wholesaler and says "two cases of the San Marzano, and the Pecorino." The voice agent worked well in the office, where everyone spoke into a headset. On the phone it hears "pick a Reno". Nothing in the language model is broken. The line carried less sound than the headset did, and the recogniser preferred words it knew.

**In plain words.** A phone call delivers about half the range of frequencies that a laptop microphone does, in small packets, some of which never arrive. Product names are rare words, so a recogniser needs help to expect them. Help it too much, or with too long a list, and it starts hearing products nobody said. Whatever is still doubtful, you read back before you act.

[Chapter 4](04-speech-and-voice-agents.md) covers what every voice agent needs: turn-taking, interruption, the latency budget and how to measure recognition. This chapter adds what changes when the audio comes from a phone and the words come from a catalogue. All the tables come from [`practice/phone_line_lab.py`](../practice/phone_line_lab.py), which uses only the standard library and runs in a few seconds. Its signal tables code and decode real waveforms. Its recogniser is a toy that compares invented words, so read those tables for their shape and not for the values.

## How a call reaches your code

Two separate things happen when a phone rings. **Signalling** sets the call up: who is calling, who answers, which audio format both sides can use, who hung up. **Media** is the sound itself.

Signalling usually means **SIP**, the Session Initiation Protocol, an "application-layer control protocol that can establish, modify, and terminate multimedia sessions" ([RFC 3261](https://www.rfc-editor.org/rfc/rfc3261.txt)). The two ends agree on an audio format by exchanging an offer and an answer ([RFC 3264](https://www.rfc-editor.org/rfc/rfc3264.txt)). The sound then travels as **RTP** packets, the Real-time Transport Protocol ([RFC 3550](https://www.rfc-editor.org/rfc/rfc3550.txt)).

```mermaid
flowchart LR
    P[Caller's phone] -- "SIP: call setup, hang-up" --> C[Carrier or telephony provider]
    P == "RTP: audio packets" ==> G[Media gateway]
    C -- "webhook: call started" --> A[Your agent]
    G == "audio over a WebSocket" ==> A
```

The two paths can fail separately. RFC 3261 says that "in general, the end-to-end media packets take a different path from the SIP signaling messages." So a call can connect perfectly and carry no sound, or sound in one direction only. When a caller reports silence, check whether audio packets arrived before you debug the model.

RTP doesn't promise delivery. Each packet carries a sequence number, so the receiver can notice a gap, and a timestamp, so it can play the audio at the right pace. Nothing in the protocol resends what was lost. A late packet is as useless as a missing one, because its moment has passed.

Most teams rent this layer. A provider terminates the call and streams the audio to you. Twilio's media streams, for example, send base64 text containing 8,000 Hz mu-law audio over a WebSocket ([message reference](https://www.twilio.com/docs/voice/media-streams/websocket-messages)). Two of its messages matter for [barge-in](04-speech-and-voice-agents.md): `clear` empties the audio that is buffered but not yet played, and `mark` comes back when a piece of audio has finished playing. Without `mark`, your code knows what it sent and not what the caller heard.

## What a phone line does to sound

The common phone format is **G.711**. It takes 8,000 samples a second and stores each one in 8 bits. A standard packet holds 20 ms ([RFC 3551](https://www.rfc-editor.org/rfc/rfc3551.txt)), which works out at 160 samples, or 160 bytes, and 64 kbit/s in each direction before headers.

**The sampling rate costs you consonants.** Audio sampled at 8,000 Hz can't hold any frequency above 4,000 Hz, half the sampling rate. Much of the hiss that separates an "s" from an "f" lies above that. This is why people spell names over the phone with "S for sugar".

**Eight bits are spent cleverly.** Sixteen-bit audio has 65,536 levels and eight bits have 256. If the levels were evenly spaced, quiet speech would fall on only a few of them. G.711 spaces them logarithmically: close together near silence, far apart near the peak. The American version is **mu-law** and the European one is **A-law**. The lab codes the same tone at three loudness levels and measures how far the signal stands above the rounding error, in decibels, where more is better. Peak level is in dBFS, decibels below the loudest value the format can hold, so -3 is nearly full volume and -40 is a quiet voice:

```
   peak level    linear 8-bit    mu-law 8-bit
      -3 dBFS        46.2 dB         38.7 dB
     -20 dBFS        29.4 dB         37.8 dB
     -40 dBFS        11.1 dB         35.0 dB
```

Mu-law gives up 7.5 dB on the loudest tone and gains 8.4 dB at -20 dBFS and 23.9 dB at -40 dBFS. A caller who speaks softly is still clear.

**The recogniser must have trained on this.** In a 2013 study of mobile voice search, a neural network trained only on 16 kHz audio made 27.5% word errors at 16 kHz and 53.5% on the same recordings reduced to 8 kHz. Trained on a mix of both, it scored 28.3% and 29.3% ([arXiv:1301.3605](https://arxiv.org/abs/1301.3605) (Yu et al., 2013)). (Narrowband is this 8 kHz phone audio, and wideband is 16 kHz or more.) A later study averaged four narrowband test sets: 25.0% error for a model trained on wideband only, and 17.8% for one of the same size trained on narrowband only or on both ([arXiv:1907.04887](https://arxiv.org/abs/1907.04887)). We found no such comparison for today's large pretrained recognisers, so test yours. Take recordings from your own line, or at least pass your test audio down to 8 kHz mu-law and back.

Raising the audio to 16 kHz before recognition makes the format acceptable to the model. It doesn't bring back anything above 4,000 Hz. Trust the sample rate in the stream's metadata and convert once. Sending 8 kHz audio labelled as 16 kHz plays it at double speed, and the transcript turns to nonsense with no error raised.

## Digits by keypad

When a value must be exact, let the caller type it. Each key plays a pair of tones, called **DTMF**: the 1 key is 697 Hz and 1,209 Hz together. Those tones can travel in two ways, as sound within the audio, or as separate event packets that say "digit 1" outright.

Prefer events. [RFC 4733](https://www.rfc-editor.org/rfc/rfc4733.txt), which defines them, warns that "low-rate voice codecs cannot be guaranteed to reproduce these tone signals accurately enough for automatic recognition." G.711 does carry the tones, but packet loss still hurts. The lab sends 500 account numbers of 8 digits both ways:

```
   packet loss    entries right, tones in the audio    entries right, events
           0%                       100.0%                        100.0%
           1%                        82.4%                        100.0%
           5%                        32.6%                        100.0%
```

One lost packet in the middle of a tone makes a hole, and the simple detector hears the digit twice. Events survive because each is sent several times, and the lab assumes three copies with independent losses. Real losses come in bursts, so real events do worse than this. A better detector would also bridge short holes. The lesson is the gap between the columns: a damaged tone has to be interpreted, while a repeated event only has to arrive once.

Keypad entry suits account numbers and order quantities. It is also a fallback when speech has failed twice on the same value.

## Teaching the recogniser your products

A recogniser chooses the words that best fit both the sound and what people usually say. "Pecorino" is rare, so "pick a Reno" can win. **Contextual biasing** gives the recogniser a list of phrases to expect and raises their scores. You will meet it as phrase hints, keyterms, custom vocabulary or speech adaptation.

### It works, and it has a price

Google researchers tested it on their own recogniser, each test carrying its own phrase list. Word error rates fell from 22.7% to 5.3% on song requests, with about 300 phrases in the list on average, and from 15.8% to 7.5% on real recordings of contact names, with about 200 ([Zhao et al., Interspeech 2019](https://www.isca-archive.org/interspeech_2019/zhao19d_interspeech.pdf)). The song requests were synthesised speech.

They then ran a test that is easy to forget. They loaded 200 phrases and played 14,000 ordinary voice searches that contained none of them, a setting they call **anti-context**. Errors nearly doubled, from 6.9% to 12.5%. The recogniser was hearing listed phrases that nobody said. Their best fix, which weakens the push at the start of a phrase, brought this back to 7.3% and kept the song result at 5.3%.

So biasing has two errors, and you need a test set for each. A **miss** is a listed product heard as something else. A **false insertion** is ordinary speech heard as a listed product. A team that tests only with sentences containing products sees only the benefit.

### The list matters more than the boost

Most APIs give you two settings, the list and the strength of the boost. It is tempting to load the whole catalogue and turn up the boost. The lab tries this with a toy recogniser, 600 everyday words and 1,994 invented product names. The names come in families of up to four that differ by one similar-sounding consonant, because real catalogues are full of near-twins. Each cell is scored on 400 words.

```
   'missed' = a product this buyer orders was heard as something else
   'false'  = an everyday word was heard as a listed product
   boost     list of 40 regulars        whole catalogue
             missed      false         missed      false
       0        51.5%       0.0%          51.5%       0.0%
       1        25.2%       0.0%          50.0%       0.2%
       2         2.8%       0.0%          49.5%       1.5%
       3         0.8%       0.2%          49.0%       6.0%
       4         0.8%       2.0%          49.0%      15.8%
       6         0.8%       8.8%          49.0%      60.0%
```

Follow the whole-catalogue columns. More boost hardly helps with misses, because every sibling gets the same push, so the recogniser still can't tell them apart. Meanwhile false insertions climb to 60%, since some product out of two thousand sounds like almost anything.

The short list behaves differently. It holds 40 products this buyer usually orders, so a regular's siblings are mostly absent. At boost 2, misses fall from 51.5% to 2.8% with no false insertion. Even here, too much boost does harm.

The table flatters the short list in one way: every buyer in it orders only their regulars. When a product off the list is ordered, the list pulls towards a regular that sounds similar. The lab doesn't measure that. Your evaluation should, with a set of orders for unusual products.

Published results on list length vary. One model that learns to attend to its phrase list did worse than a simpler biasing method when the list averaged 3,255 phrases (14% word errors against 5.2%) ([arXiv:1808.02480](https://arxiv.org/abs/1808.02480) (Pundak et al., 2018)). Another barely moved on GigaSpeech, from 11.8% with no list to 12.0% with 2,000 unrelated phrases ([arXiv:2202.09003](https://arxiv.org/abs/2202.09003) (Zhang and Zhou, 2022)). Neither paper used families of near-identical product names. Measure on your own.

Vendors' advice points towards short lists too. Deepgram caps its list at 500 tokens and recommends the "most important 20-50 terms" ([keyterm docs](https://developers.deepgram.com/docs/keyterm)). Azure advises no more than 2,000 phrases and warns that "a longer phrase list will impact quality and latency" ([phrase lists](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/improve-accuracy-phrase-list)). Google says its boost "can also increase the likelihood of false positives" ([model adaptation](https://docs.cloud.google.com/speech-to-text/docs/adaptation-model)).

### Building the list per call

The phone gives you a useful fact before anyone speaks: the calling number. Use it as a hint to who is ringing.

1. Look up the account by number. Confirm who is calling before you reveal anything, because caller numbers can be faked.
2. Load what this buyer ordered recently, plus the names they use for things ("the usual oil").
3. Add a few terms the agent is about to need: the delivery days on offer, or the products in a promotion it just mentioned.
4. Change the list as the call moves on. When you ask for a date, product names only do harm.

An unknown caller gets the best sellers and a lower boost. After recognition, pass the words to the [order-line matcher](../../../data-science/05-time-series-and-recommenders/notes/04b-matching-order-lines-to-a-catalogue.md), which picks one product and one quantity or abstains. Keep the recogniser's alternatives if it offers them, because the matcher may know that this buyer has never bought the first choice and buys the second every week.

Prompting a general model such as Whisper is a weaker form of this. Its prompt field "expects the transcription of the previous speech segment rather than a list of biasing words", say the authors of one study. With a 70-word list, errors on the rare words fell from 23.7% to 18.0% on average, but errors on the other words rose on every dataset, and overall error was higher on 6 of 11 ([arXiv:2502.11572](https://arxiv.org/abs/2502.11572)).

## Who picked up?

When your agent places the call, the first question is whether a person answered. **Answering machine detection**, or AMD, guesses from the sound: people say a short "hello?" and wait, while a greeting talks on.

It is a guess against a clock, so both errors are built in. Wait longer and a real person hears silence and hangs up. Decide sooner and you start talking to a greeting. Twilio's guide says plainly that its detector "will not always return the right answer" and may "interpret a very short two-second voicemail greeting as a human picking up" ([AMD docs](https://www.twilio.com/docs/voice/answering-machine-detection)). It publishes no accuracy figure, and we found no independent one.

Design for the wrong answer:

- **Open with a line that works either way.** "Hello, this is the ordering assistant for Northside Foods" suits a person and a machine.
- **Keep listening.** A beep, or a greeting that runs on over your opening line, overrides the first verdict.
- **Treat "unknown" as a person.** Talking to a machine wastes a call. Leaving a person in silence costs more.
- **Choose the mode for the task.** Twilio can answer as soon as it has an opinion, or wait for the greeting to end. Only the second lets you leave a message that isn't cut off.
- **Say nothing private in a voicemail.** You don't know who will play it.

Keep machine-answered calls out of your quality metrics. A monologue at a voicemail is neither a failed conversation nor a successful one. Rules on outbound and automated calls, and on consent to record, differ by country, so get legal advice for yours.

## Reading back

Biasing lowers errors without removing them. The last defence is to say what you heard and let the caller object. A children's hospital had residents read verbal orders back. It reported order errors falling from 9.1% of 70 orders to none of 75 (self-reported; a small before-and-after comparison with no control group) ([press release](https://www.cincinnatichildrens.org/news/release/2006/5-verbal-order-errors)).

There are two ways to do it:

- **Explicit:** "That's two cases of San Marzano, is that right?" It costs a turn and gets a clear answer.
- **Implicit:** "Two cases of San Marzano. Anything else?" It costs a second or so, and relies on the caller to interrupt.

An old Microsoft guide to speech applications gives the rule that still holds: confirm explicitly where "the cost of a misunderstanding is high", and use a confidence threshold to decide which values need it ([guide](https://learn.microsoft.com/en-us/previous-versions/office/developer/speech-technologies/ms873258%28v=msdn.10%29)). Callers' taste depends on how it goes. In one study, they preferred a single confirmation at the end, with fewer turns, when nothing was wrong, and explicit checks when there was an error ([Sagawa et al., Interspeech 2004](https://www.isca-archive.org/interspeech_2004/sagawa04_interspeech.html); we read only the abstract).

So spend confirmations where doubt is. The lab confirms a line when the recogniser's best guess beat its second by a small **margin**. It assumes a confirmation takes 4 seconds and that callers catch 9 wrong lines in 10.

```
   confirm when margin is     lines confirmed    wrong lines booked    added per call
   never                             0.0%                4.9%             0.0 s
   0 (a tie)                         6.8%                2.1%             2.2 s
   1 or less                        41.0%                0.6%            13.1 s
   2 or less                        64.5%                0.4%            20.7 s
   always                          100.0%                0.4%            32.0 s
```

Checking only the ties, about one line in fifteen, removes more than half the wrong lines for two seconds a call. Checking everything costs 32 seconds on an eight-line call and ends no better than checking two-thirds. It can't reach zero, because callers sometimes say yes to a wrong line.

A read-back protocol for an order:

1. **Say what will be booked, not what was said.** Read the matched product, size and unit: "San Marzano, the two-and-a-half-kilo tins, two cases." Repeating the caller's own words hides a matching error.
2. **Confirm doubtful lines as they come,** while the caller still remembers what they said.
3. **Offer two choices when it is close:** "Pecorino Romano or Pecorino Toscano?" A yes-or-no question invites a distracted yes.
4. **Read back digits one at a time,** and say "one five, fifteen" for a quantity that sounds like another.
5. **Always finish with a short summary** of the number of lines, the total and the delivery day, and wait for a clear yes before you place the order.
6. **After two failures on one value, change the channel.** Use the keypad, a text message with the order, or a person.

Step 5 is where a conversation becomes a commitment. What the system may do after the yes is in [a write that moves money](../../03-harness-engineering/notes/03b-mcp-write-safety-and-async-tools.md#a-write-that-moves-money-what-the-model-may-decide).

## Pitfalls

- **Testing on clean audio.** Symptom: good scores in the office and poor ones live. Fix: record your own line, or pass the test set through 8 kHz mu-law, and report phone results separately.
- **Loading the whole catalogue as hints.** Symptom: small talk turns into products. Fix: a short list per caller, and a test set that contains no products at all.
- **Trusting the sample rate you expected.** Symptom: fluent nonsense and no error. Fix: read it from the stream and assert it on the first packet.
- **Reading back the transcript.** Symptom: the caller says yes and the wrong size arrives. Fix: read back the matched product, size and unit.
- **Treating the AMD verdict as fact.** Symptom: people hear half a voicemail message. Fix: keep listening after the verdict, and let later sound overrule it.
- **Using the calling number as a login.** Symptom: someone who fakes a number hears another buyer's order history. Fix: use it to choose hints, and authenticate before you share or change anything.

## Try it

Run [`practice/phone_line_lab.py`](../practice/phone_line_lab.py), then answer:

1. A colleague says that raising the boost from 2 to 6 "can only help recall". Use the boost table in "The list matters more than the boost" to answer them, for both lists.
2. Your phone agent upsamples everything to 16 kHz, so a colleague proposes dropping the 8 kHz test set. What do you say?
3. The agent handles calls of 30 lines. From the last table, estimate the added time for "a tie" and for "always". Which would you ship, and what would you do for the lines it doesn't confirm?
4. You have 200 recorded orders for biasing tests. Every one contains at least one product from the list. What is missing?

<details><summary>Answers</summary>

1. With the 40 regulars, misses stop improving at boost 3 (0.8%), while false insertions go from 0.0% at boost 2 to 8.8% at 6. With the whole catalogue, misses stay near 49% and false insertions rise from 1.5% to 60.0%. Past a small boost you buy only harm.
2. Upsampling changes the format and restores nothing above 4,000 Hz. The audio is still narrowband, so it still needs its own test set.
3. The table is for 8 lines, so multiply by 30/8. A tie adds about 8 seconds and "always" adds 120 seconds. Ship "a tie" or "1 or less" (13.1 × 30/8, about 49 seconds), depending on what a wrong line costs. Cover the rest with a summary at the end and a written confirmation by text or email.
4. Two sets: ordinary speech with no listed product, to count false insertions, and orders for products that are not on the caller's list, to count how often the list pulls them to the wrong regular.

</details>

## Interview checklist

| Question | Answer |
|---|---|
| What is the difference between SIP and RTP? | SIP sets up and ends the call. RTP carries the audio, usually over a different path, so a call can connect and still be silent. |
| Why does a good recogniser do worse on the phone? | Phone audio is sampled at 8 kHz, so nothing above 4 kHz survives, and packets go missing. A model trained only on wideband audio has not seen that. Upsampling doesn't restore it. |
| What is mu-law for? | It spaces 256 levels logarithmically, so quiet speech keeps detail that evenly spaced levels would lose. |
| How should you collect an account number on a call? | By keypad, sent as DTMF events and not as tones in the audio, since a lost packet can corrupt a tone while a repeated event still arrives. Then read it back. |
| How do you get a recogniser to hear product names? | Contextual biasing with a short list per caller, taken from their order history, and a modest boost. Then a matcher that can abstain. |
| What is the risk of biasing, and how do you test for it? | False insertions, where ordinary speech becomes a listed phrase. Test on speech with no listed phrase, as well as on speech that has them. |
| Why not load the whole catalogue? | Similar names all get the same boost, so misses barely fall, and with thousands of phrases something always sounds close. |
| When do you confirm explicitly? | When a mistake is costly or the recogniser's margin is small. Confirming everything adds time, and callers still wave some errors through. |
| How far do you trust voicemail detection? | As a first guess. Open with a line that suits a person or a machine, keep listening, and exclude machine-answered calls from quality metrics. |

## Next

[Chapter 5 — How image generators work](05-how-image-generators-work.md) turns from understanding media to making it, starting with how a diffusion model gets from noise to a picture.

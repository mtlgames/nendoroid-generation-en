# Story synopsis for translators

Read this before translating any slice. Names follow `glossary.md`. "Suggested" English marks phrases that return in
other files; use the same wording there. 

**The story in five lines.** Nendoro World is a small, happy world held up by the power of smiles. The Negakurai Army,
energy beings who enjoy other people's tears, crash there and take over minds and bodies. Their ruler Negakurai is freed,
learns that the world was *made* from smiles flowing in from outside, and leaves to cut them off at the source. The heroes
follow to the Real World (ours), where people's smiles at Nendoroid figures are what created them. The figures and
the heroes win those smiles back, and Negakurai, who was only lonely, is given a flower and accepted as a friend.

**How the script files work**
- File prefix and game chapter: ch00 = Chapter 1, ch01 = 2, ch02 = 3, ch03 = 4, ch04 = 5, ch05 = 6.
- Inside one mainNN, `st..` files hold map scenes and `talk_NN` files the longer talks. The dump order is not always the
  playing order: a talk often belongs in the middle of an `st` file. Check both before deciding who "that" or "it" is.
- Student, Forest Resident, Cavewoman, Explorer, Sister, Shrine Maiden and Dancing Girl lines at the top of a room are ambient
  chatter. The same lines return in ch04, ch05, the hub and the side missions: always word them identically.
- Leader variants: in ch04_main11 `talk_00` and ch05_main06, main07 and main08 `talk_00`, a run of near-identical lines means
  only ONE is shown, spoken by the party leader. Each must fit the same question before it and the same answer after it.

## Who is who

Everyone is female except the enemies noted below. "No honorific" means the bare name.

### Heroes
| Character | Role, partners | Addresses others (JP -> English) | Voice in this script |
|---|---|---|---|
| Black★Rock Shooter | Investigates the school in ch00; later sets off alone to free Dead Master | bare names; キミ -> you | Straight, boyish, earnest; says sorry easily. 「わたしは、怒る!!!」 |
| Gumako | Comic heart of the story; carries a flower to the temple through ch00-ch03, leads ch04 | everyone -chan, in the end ネガクライちゃん -> Negakurai-chan | ぐま / ぐまよ -> "guma"; own name for "I". 「可愛いぐまーーーー!!!!!」 |
| Haruhi | Joins ch00_main01 out of curiosity; with Black★Rock Shooter and Arf | みくるちゃん -> Mikuru-chan, 有希 -> Yuki; others bare; sometimes a full name (間桐桜) | Bossy, thrilled by trouble; long sighs. 「はぁ～～～……。話にならないわ。」 |
| Arf | Joins ch00_main01 after being controlled; Fate's familiar | bare names; あんた -> you | Tough big-sister talk (～だい, ～さ, ～ねぇ). 「あたしとしたことが負けちまったよ。」 |
| Louise | Forest games trio with Nanoha and Millhiore; Holy Stone | bare names; ミルヒ -> Millhi; あんた when angry | Tsundere. 「べ、別に、あの子のために頑張ったんじゃないし……。」 |
| Nanoha | Same trio; close to Fate | -chan (ルイズちゃん, ミルヒちゃん, フェイトちゃん, ネガクライちゃん); -san for the two Black★ girls | Warm, forward-looking, never hates anyone. 「みんなでゴールを目指そう!」 |
| Millhiore (nameplate Millhi) | Same trio; dog ears and tail | everyone -san | Polite, trusting, princess-like. 「はい!張り切って行きましょう!」 |
| Illya | Runs the forest games while possessed; later wants payback; food and cake plot | bare names | Childlike and proud; much crueller while possessed. 「わざわざ手に入れてきたのに、妙な略し方しないでよ。」 |
| Mayuri | Searches the cave in ch02; tricked into freeing Negakurai | -chan; even エゴイスターくん -> Egoister-kun | "Mayushii" for herself, なのです, Tutturu. 「まゆしぃビックリだよ～!」 |
| Dead Master | Possessed from her first scene (see Late reveals); herself from the end of ch04_main10 | real: まゆりさん -> Mayuri-san; possessed: まゆり, 凛 bare | Possessed: cool, controlled, slightly mocking. Real: gentle, sorry, sometimes です/ます |
| Rin | Joins ch02_main01; protective of Mayuri; reads the seals | bare names; アンタ / あなた -> you | Sharp, sceptical, impatient. 「もう!話の腰を折ってくれちゃって!」 |
| Kurisu | Researcher of the power of smiles; cake trio with Saber and Mikuru | bare names, also まゆり, ぐま子 | Dry, scientific, quick comebacks. 「食べ物限定なのね。」 |
| Saber | Cake trio; very fond of food | bare names; Illya is イリヤスフィール -> Illyasviel; 貴方 -> you | Formal, knightly, solemn even about strawberries. 「美味しいものを。」 |
| Mikuru | Cake trio; pours tea | -san (セイバーさん, 牧瀬さん, 紅莉栖さん) | Timid: ふえぇ, ～ですぅ. 「ふえぇ～!な、なんですか!?」 |
| Yuki Nagato | Joins ch04_main00 to help Gumako | no names | Flat fragments. 「了解。ミッション開始。」 |
| Rider | Possessed in ch04_main01, then joins; devoted to Sakura | サクラ (in katakana) -> Sakura, bare; 貴方 -> you | Calm です/ます, dry asides. 「そこはブレませんね。」 |
| Sakura | Runs from the heroes in ch04_main04-05 because she ate Illya's cake | イリヤちゃん -> Illya-chan, フェイトちゃん -> Fate-chan, ルイズさん -> Louise-san; ライダー bare, with casual speech | Gentle and polite, with a sharp edge. 「全部食べてしまいまして。」 |
| Black★Gold Saw | Possessed swordfighter in ch04_main03, then joins | bare names; あんた | Cool, lazy confidence, mixes ～わね and ～だね. 「ハウスダストみたい。」 |
| Fate | Possessed in ch04_main06, then joins; Nanoha's friend, Arf's partner | bare names | Quiet, direct, serious. 「話を聞かない人だ。」 |
| Marisa | Running gag, ch00, ch03, ch04; joins ch05_main00 | お前 / お前ら -> you | Rough, breezy ～ぜ. 「茶菓子も食べてたぞ!文句あるか!」 |
| Remilia | Running gag, ch01, ch02, ch04_main05; joins ch05_main00 | 貴方 / 貴方たち -> you | Haughty little noble, 「高貴なる私が……」; understated insults |
| Reimu | Drinks tea in the occupied temple; joins ch05_main00 | あんた -> you | Unbothered, blunt, perceptive. 「ゆっくりお茶も飲めやしない。」 |

Pairs and trios to keep in mind: Nanoha + Fate (+ Arf), Louise + Millhiore + Nanoha, Saber + Kurisu + Mikuru, Rin + Mayuri,
Rider + Sakura, Haruhi + Yuki + Mikuru, Reimu + Marisa + Remilia, Black★Rock Shooter + Dead Master.

### Villains (the Negakurai Army)
| Character | Role | Sex, addresses | Voice |
|---|---|---|---|
| Negakurai | Ruler of the army; cannot stand anyone else smiling; in truth lonely | **she** (she says アタシ; five heroes call her 彼女 in ch05_main07). お前たち -> you | Commanding and theatrical, loves resistance. 「怒れ!憎め!そしてそれをアタシにぶつけろ!」 Flustered once she is seen through |
| Kokurei | Right hand; possessed Dead Master | **she** by speech (私, ～のよ, ～わ); no pronoun in the script. ネガクライ様 -> Negakurai-sama | Cold and formal, then explodes. 「くそくそくそくそっ!!!!!」 Writes a daily poem about her lord (cavern) |
| Barizogarn | Heavenly King; possessed the Smile Statue | he (オレ). ネガクライ様 | Crude and loud, laughs ケッケッケッ; proud of running away |
| Isekotts | Heavenly King; the cave "boss"; possessed Black★Gold Saw | he (オレ様). | Shouts with small katakana, ～だぜェッ! Wants to be the leader |
| Pumpkina | Heavenly King; possessed Fate | she (あたし, own name) | Bubbly, stretched vowels, キャハッ; heartless fun. 「楽しいからでーす!」 |
| Bysteria | Heavenly King; possessed Illya | she (わたし). | Shrill and vain, ムキーッ!, キーーーッ!!! Obsessed with statues of herself |
| Monster / Minion Monster | Ordinary Egoisters | he or it (オレ). | Dim, honest bullies who love getting in the way |

### Important NPCs
- **Maid** (Nendoro Manor): runs the hub, very polite service talk (～でございます). Calls the player's party 皆様 -> "everyone".
- **Shopkeeper**: Nendoro Department Store branch; friendly, trailing ～ですー.
- **Carpenter**: repairs the elevator; casual ～っス. 「ちょうど良かったっス。」
- **Dancer**: introduces dance mode; chanting refrain 「音楽に合わせてあなたは踊る…。」 -> "To the music, you dance..."
- **Cavewoman**: broken speech. 「ここ…洞窟…。暗いから、足元に注意しろ。」 -> "This... cave... Dark. Watch feet."
- **Huntress** (ch01) and **Amazoness** (ch03): ordinary girls under mind control; stiff and absurd while controlled,
  confused and polite after they are beaten.
- **Smile Statue** (nameplate): the statue itself never talks. Whenever it "speaks", it is Barizogarn inside it.

## Late reveals

Don't hint at these earlier. Keep the `???` lines in the right *voice*, but give no name, sex or title away.

| Secret | Before | Revealed in |
|---|---|---|
| The creature scribbling at school (???) is Barizogarn, one of the Four Heavenly Kings | ch00_main00-02 | ch04_main01 `talk_02` |
| Illya is possessed through the whole forest game; something leaves her body (???) | ch01_main00-02 | possession: ch01_main02 `st06_s000`; that it was Bysteria: ch04_main11 `talk_01` |
| Dead Master is possessed from her first line, and the "precious thing" she seeks is Negakurai's prison | ch02_main00-01 | ch02_main02 `st02_s001` |
| The one possessing her is Kokurei | ch02_main02 to ch04_main10 `talk_02` (still ???) | ch04_main10 `talk_03`, when Negakurai says the name |
| The cave "boss" (???) is Isekotts | ch02_main01-02 | name: ch04_main03 `talk_01`; that he was the boss: ch04_main11 `talk_02` |
| The being in the capsule (???) is Negakurai | ch02_main02, until Dead Master names her | same scene |
| あのお方, whom Dead Master serves, is Negakurai | ch02_main01-02: use no "he" or "she" | ch02_main02 |
| The girl who overhears the fruit plan (???) is Pumpkina | ch03_main00, ch03_main02 | ch04_main06 `talk_02` |
| The hostile Rider, Black★Gold Saw and Fate are possessed | ch04_main01, main03, main06 | in the same fight (monster, Isekotts, Pumpkina) |
| Sakura is NOT possessed; she only ate Illya's cake | ch04_main04 to main05 `talk_02` | ch04_main05 `talk_03` |
| The army are Egoisters, energy beings from another dimension, exiled as criminals | ch04_main09 only guesses | ch04_main11 `talk_04` |
| Nendoro World was created by smiles from outside | earlier: it is only "supported" (支える) by them | ch04_main11 `st05_s004` |
| The "giants" are ordinary humans; the "fakes" are Nendoroid figures under possession; the heroes were born from people's smiles at those figures | ch05_main00-01 | ch05_main02 `talk_02` |
| Fate's sudden weakness is not ordinary tiredness: the heroes fade as smiles decrease. Reimu only hints | ch05_main02 `st01_s011` | ch05_main03 `talk_02` |
| The ??? voices are the freed figures, thanking the heroes | - | ch05_main05 `st09_s012`; again in ch05_main08 |
| Negakurai is lonely and wanted to join in | hint: 「アタシ以外の誰かが笑ってることが」 (ch04_main10) | ch05_main08 `st10_s005`, `talk_05` |

Mind control and possession are different things. **Mind control** (精神支配) works by eye contact, leaves victims without memory,
and a good beating ends it. **Possession** (乗っ取る, 憑依, 取り憑く) puts an Egoister inside the body, and only works on
someone unconscious.

## Chapter 1 (ch00 files)

- **ch00_gakkou_main00** (A Strange Rumor): Gumako screams with joy over a flower she grew and sets off to offer it at the temple.
  Black★Rock Shooter misreads this as a plan to save the school (Gumako: よくわからないけど -> "I don't really get it, but...") and
  starts looking into the strange phenomena. She finds sad-looking graffiti that won't come off, follows a shadowy figure, and is attacked by
  students who remember nothing afterwards. Then the Maid welcomes her to Nendoro Manor (hub tutorial). `talk_00` is a disclaimer
  by Gumako straight to the player.
- **ch00_gakkou_main01** (Strange Phenomena): Students are attacking people. Black★Rock Shooter mistakes Haruhi for one of them; it was the
  other girl. **Haruhi joins** because it looks like fun. They catch **Arf** proudly drawing the ugly graffiti; beaten, she is
  shocked by it, can't erase it and **joins**. They conclude that an unknown creature controls people.
- **ch00_gakkou_main02** (On the Academy Roof): Marisa's first gag scene (her own harmless drawing). Controlled students guard the roof.
  There ??? (Barizogarn) possesses the school's beloved Smile Statue and orders them to cry; Black★Rock Shooter answers 「わたしは、怒る!!!」 ->
  "I'm not going to cry. I'm going to get MAD!!!" and learns ★RockShoot. He is driven out, but the statue's face turns to crying.
  Even he doesn't know why. He runs off laughing and the three give chase.

## Chapter 2 (ch01 files)

- **ch01_mori02_main00** (Let the Games Begin): Louise wants to enter the forest games but won't ask anyone. Gumako almost joins, then
  remembers the temple. **Nanoha and Millhiore** invite Louise. Illya, in charge, explains little. First trial: blank-faced huntresses who
  "beat up good friends" (仲良しは、やっつける!). Second: a quiz on one cake for three people. Nanoha and Millhiore share it; Louise had another answer in
  mind; Illya wants them to fight for it.
- **ch01_mori02_main01** (Best Friends Quiz): Louise must choose which friend to save. 「ふたりとも助けるってね!」 -> "I'm saving them both!" She
  learns Explosion. Next, a huntress tells Millhiore her friends insult her behind her back; Millhiore is furious, but at the liar. The three
  notice that every trial tries to make them quarrel, and cheerfully decide that must be the trial.
- **ch01_mori02_main02** (To the Goal): Remilia's first gag scene. At the goal Illya orders the three to fight one another, because she wants
  to see them sad. They refuse and beat her. ??? (Bysteria) leaves her body, insisting 「誰がおばけよ!!!わたしはエネルギー生命体!」 -> "Who are you calling
  a ghost!? I'm an energy being!" Illya faints, vowing revenge.

## Chapter 3 (ch02 files)

- **ch02_dokutsu_main00** (Nendoro Cave Treasure): Mayuri looks for whatever caused a flash and a boom in the cave (Gumako passes by, temple
  gag). She greets a small creature as a new friend; **Dead Master** drives it off and **joins** her in exchange for help finding
  "something important". She explains Egoisters and mind control suspiciously well.
- **ch02_dokutsu_main01** (Treasure Scramble): **Rin joins**, distrustful of Dead Master, and keeps being interrupted when she asks what they
  are looking for. The loud cave "boss" (??? = Isekotts) recognises Dead Master and says he has destroyed アレ -> "that thing". Dead Master
  says truthfully that she can't stand him. Rin's lines in ( ) are thoughts.
- **ch02_dokutsu_main02** (What Is the Treasure): Remilia's second gag scene, almost word for word the first. The boss gives himself away,
  digs up a capsule covered in stickers and runs. Dead Master has Mayuri tear the stickers off, which only an uncontrolled native can do.
  **Negakurai is freed.** "Dead Master" reveals that she is an Egoister using a stolen body and thanks Mayuri and Rin for being
  fooled. First use of the army's oath. Negakurai's speech is archaic here (～ておる); later she is more casual.

## Chapter 4 (ch03 files)

- **ch03_nendo_mori_main00** (Wishing for Smiles): At last Gumako offers her flower. Kurisu says the power of smiles is falling and suggests fun;
  Gumako goes home to plan a school festival. **Saber** and **Kurisu** decide on a big cake and recruit **Mikuru** because she looks like
  a baker. Fruit list: strawberries, melon, blueberries (Kurisu first says *eggplant*, because strawberries and melons are technically
  vegetables). ??? (Pumpkina) overhears. Controlled Amazonesses close the forest "to give you trouble".
- **ch03_nendo_mori_main01** (Where's the Fruit): Three fruits, three silly blockades: blueberries ("our tree"), melon ("you are the pests"),
  strawberries (they must eat them all, though they're ill). Saber solemnly swears to rescue "you, and the strawberries". Victims
  blame "someone we don't know".
- **ch03_nendo_mori_main02** (Wish upon the Holy Tree): Marisa's mushroom gag. ??? wants to snap the Holy Tree for fun; Saber learns Excalibur
  and beats her. She then asks sweetly to join the prayer for sweet fruit, prays for the opposite, and the star-shaped fruit tastes of
  mud and acid. All three collapse and go home. Callback: Mikuru worries about "something like an eggplant".

## Chapter 5 (ch04 files)

- **ch04_nendoworld_main00** (Trouble at the Academy): Gumako returns to a school covered in graffiti and beats a controlled student, whom she thinks she has
  given amnesia. **Nagato joins** and explains that the Negakurai Army holds the school. A monster nearly hypnotises both; **Arf**
  rescues them and **joins**.
- **ch04_nendoworld_main01** (Suspicious Shadows): Rider, possessed by a monster, hates the school's joy; freed, **Rider joins**. The leader
  introduces himself as Barizogarn of the Four Heavenly Kings, loses, and flees (「とりあえず、ズラかるか!!!」). The students recover, but not the
  statue. New idea: erase the graffiti with a Holy Stone. **Arf leaves** to tell Haruhi and Black★Rock Shooter, whom she forgot.
- **ch04_nendoworld_main02** (Seeking the Holy Stone): Cave. Gumako, Nagato and Rider meet **Louise (joins)**, who is fetching help because
  the army wants to smash the Holy Stone. Millhiore reports that Nanoha is alone against a swordfighter with a huge blade.
- **ch04_nendoworld_main03** (The Black-Gold Fencer): Black★Gold Saw taunts them; beaten, she is freed and Isekotts comes out. He tries to
  break the Holy Stone, touches it and vanishes screaming: wicked people can't touch it. **Nanoha and Black★Gold Saw join.** Illya has gone off
  alone to find the one who possessed her, so they split up to search.
- **ch04_nendoworld_main04** (The Negakurai Army): Forest. Minions block them on principle. They find Haruhi, Black★Rock Shooter and Arf next to Illya, who
  has collapsed from hunger (the stomach noise is hers). Sakura overhears "hungry and angry" and runs. Nanoha and Arf take
  Illya to school; **Haruhi and Black★Rock Shooter join** Rider in the chase.
- **ch04_nendoworld_main05** (The Girl in the Forest): Double misunderstanding: Sakura thinks they were sent by Illya; Haruhi declares everyone
  possessed (「わかったわ!あなた、あのモンスターに操られているのね!」, said to Sakura and then to Remilia). After the fight nothing comes out of anyone.
  Remilia: 「貴方たちが無くした頭のネジかしら?」 -> "Perhaps the screws you lost from your heads?" Sakura confesses to つまみ食い -> "a little taste"
  that became the whole cake. **Sakura joins**; all agree to bake a new one, which needs fruit from the Holy Tree.
- **ch04_nendoworld_main06** (A Prayer at the Tree): Louise, Sakura and Nanoha save Mikuru, who says the enemy has a strong helper: Fate, possessed.
  Nanoha: 「わたしたちは仲間じゃない!友達だよ!」 -> "We're not just her allies! We're her friends!" Pumpkina comes out, now named. Together they pray and get the fruit.
  Sakura apologises, Illya scolds and then forgives her, and everyone eats (仲直りのケーキ -> "make-up cake"). **Kurisu, Illya, Fate, Saber and Mikuru join.**
- **ch04_nendoworld_main07** (A Mysterious Wizard): Saber, Illya, Kurisu and Fate go for the Holy Stone. Marisa's third gag. The stone needs a wish, not
  force, and turns into an eraser: the Eraser Stone (消しイシ).
- **ch04_nendoworld_main08** (Eraser Stone Power): All graffiti is erased and the Smile Statue smiles again. Illya and Black★Gold Saw still
  want payback, so everyone will look for Negakurai. Gumako remembers the light in the cave.
- **ch04_nendoworld_main09** (A Light in the Cave): Gumako and Kurisu meet Rin and Mayuri smashing ugly statues. Rin tells what happened in ch02.
  Bysteria, named here, defends her portraits; Kurisu has Mayuri push one pillar and the statues roll away. They find the stickers that
  sealed Negakurai. One group studies them; the rest plan to go to the temple. Black★Rock Shooter runs ahead to save Dead Master.
- **ch04_nendoworld_main10** (The Temple Rumor): Black★Rock Shooter politely calls out at the front door. "Dead Master" agrees to give the body back if beaten,
  so that it returns battered. **The real Dead Master is freed and joins.** The spirit rages at the others until Negakurai
  strikes her down: her name is Kokurei. Negakurai explains that she hates anyone but herself smiling, and wants them to come at her in anger.
- **ch04_nendoworld_main11** (Clash with the Army): The four Heavenly Kings block the way one by one, each beaten and mocked. (The unlabelled lines at the
  top of `talk_00` are leader variants shared with ch05_main08.) Negakurai refuses to fear the sealing item, reveals that
  smiles from another world created this one, and leaves to stop them so that it vanishes. Gumako: "What do we DO, gumaaa!!?"

## Chapter 6 (ch05 files)

- **ch05_realworld_main00** (Door to the Unknown): Gumako's panic annoys Reimu, who is having tea in the temple with Marisa and Remilia. **All three join.**
  Reimu's offhand 「祈ればいいんじゃない?」 -> "Why not just pray?" is the solution: everyone prays at the Altar of Smiles. A door opens to a
  forest of enormous leaves, and a giant walks by. They wonder if giants are the gods of smiles.
  (Haruhi's punishment for gloom: ten laps around the temple.) The unnamed lines about lost things are humans.
- **ch05_realworld_main01** (Forest of Giants): Nanoha and Fate find Barizogarn, and with him a second Fate who steals the locals' smiles. The two
  learn the Union Skill Absolute Cannon. Everyone sets off after the fakes.
- **ch05_realworld_main02** (Beware of Fakes): Fate beats Fake Fate, who drops lifeless; Gumako thinks she's dead. She is a doll. The heroes realise
  what they are (see Late reveals): some are shaken, Gumako and Mayuri delighted. They decide to rescue their 分身 -> "other selves". Fate
  staggers and is sent home to rest; Reimu suspects more.
- **ch05_realworld_main03** (Negakurai Castle!): Reimu, Rider and others find the fakes in a hideout under the Real Forest, planning tiny crimes
  with great seriousness (see phrases). Freeing dolls one at a time is hopeless and the heroes are weakening. Half go
  home to find a way to free all dolls at once.
- **ch05_realworld_main04** (Battle at the Castle): Dead Master and Sakura fight their own fakes. More heroes run out of strength and return,
  leaving only Arf, Black★Gold Saw, Saber, Louise and Gumako.
- **ch05_realworld_main05** (As Long as We Smile): The five, barely standing, face Pumpkina and an army of copies and won't give up. A light
  frees every doll: those at home had reversed the flow of smiles. The dolls (???) fly off to apologise to people. Negakurai invites the heroes in; everyone
  gathers again and a rift in space opens.
- **ch05_realworld_main06** (Otherworld Labyrinth): All four Heavenly Kings attack together with no teamwork (グダグダ gag), lose, and claim they were
  only testing the heroes. Their excuses are the one thing they agree on.
- **ch05_realworld_main07** (With All Our Might): Kokurei bars the way; Rin fights for Mayuri's sake. Kokurei breaks down, feels unworthy of her
  lord, and lets them pass. The leader variants call Negakurai "her".
- **ch05_realworld_main08** (A Vow of Smiles): `talk_00`: Negakurai demands they accept being erased; everyone refuses in character. Beaten once,
  she absorbs negative feelings. The ??? voices say some people forgave the dolls; the heroes power up and win.
  "One smile is enough to make our power limitless." The army begs her to go on; she says 「もういい」 -> "Enough." and offers herself for
  sealing. Nanoha's 「はい封印」 -> "There, sealed." does nothing on purpose. The heroes see that she is lonely; she denies it furiously. Gumako gives
  her a flower, closing the ch00 flower story, and calls her a friend. Last line, to the player: 「そう、キミの傍らで……」 ->
  "Yes, right by your side..." (the figure on your shelf). `after_clear`: the Mysterious Cavern opens.

## Mysterious Cavern and hub (file 12)

- The hub gives every hero three lines by mood (bad, normal, good). Some are catchphrases from her home series.
- Cavern bosses in order: the "Smile Statue" (Barizogarn; pun on どうぞ "go right ahead" and 銅像 "bronze statue", then he tells himself to shut up; needs a new English pun), Barizogarn insisting he
  was never the statue and has "never lost before", Bysteria (proud of her eyes), Isekotts (「地獄の門番」 -> "Hell's Gatekeeper"), Pumpkina, all four as
  ネガクラインジャー -> "Negakuranger" (sentai parody), Kokurei (caught talking about her poems), then Negakurai three times:
  lonely and proud of her "hospitality", transformed as a "surprise", and finally "another me". She remains friendly: "Congratulations on clearing it. Come again."

## Recurring terms and phrases

### Terms (all new unless noted)
| JP | Suggested EN | Where, note |
|---|---|---|
| 笑顔のチカラ / 笑顔パワー | the power of smiles / smile power | everywhere; what the world runs on |
| 笑顔の神様 | god of smiles | ch04_main11, ch05_main00; 神様 alone: "god" |
| エゴイスター | Egoister(s) | ch02, ch04_main11; the villains' species |
| エネルギー生命体 | energy being | ch01_main02, ch04_main11 |
| 乗っ取る / 憑依 / 取り憑く | take over / possession / possess | keep apart from mind control (精神支配, glossary) |
| 操る | control | milder word for either |
| 封印 / シール | seal / sticker | ch02_main02, ch04_main09-11: the stickers *are* the seal; Mayuri sees only "stickers" |
| カプセル / 箱 / 流刑ポッド | capsule / box / exile pod | the same object seen by Rin, by Mayuri and Kurisu, by the villains |
| 原住民 | natives | villains' word for whoever lives in the world they are in |
| 手下 / シモベ / 雑魚 | underlings / servants / small fry | ch02 onward |
| あのお方 | the Great One | ch02_main01-02; hides the sex |
| イリヤスフィール | Illyasviel | Saber, Louise once, narration |
| 聖樹の実 | fruit of the Holy Tree | ch04_main05-06 |
| 偽物 / 偽フェイト | fake / Fake Fate | ch05; nameplates "Fake X" |
| 人形 | doll | ch05_main02 on; never "figure" in dialogue before the reveal |
| 分身 | other selves | ch05_main02 |
| 巨人 | giants | ch05_main00-01 |
| 負の感情 | negative feelings | ch05_main08 |
| 時空の裂け目 | rift in space and time | ch05_main05 |
| アブソリュートカノン | Absolute Cannon | ch05_main01; Nanoha + Fate Union Skill |
| 渡り鳥のお札 | Migratory Bird Charm | explorer's line in every cave; item that takes you home |
| 魔除けのコロン | Warding Cologne | shrine maiden's line in every temple; keeps monsters away |
| 学園祭 | school festival | ch03_main00, ch04_main00 |

### Running gags and returning lines
| JP | Suggested EN | Where |
|---|---|---|
| 全てはネガクライ様の笑顔のために! | All for Negakurai-sama's smile! | the army's oath: ch02_main02, ch04_main11 |
| 我が笑顔のために! | For the sake of my smile! | Negakurai, ch02_main02 |
| 泣かす / 泣かせてやる | I'll make you cry! | all villains, ch00 to ch05; never "make you pay" |
| おぼえてろよ～っ!!! | You'd better remember this!!! | ch02_main00, twice. Dead Master replies 「あなたの顔なんて、覚えていたくもないわ」 -> "I don't even want to remember your face", so "remember" must stay |
| ズラかるか!!! | Let's scram!!! | Barizogarn, ch04_main01 and main11 |
| ケッケッケッ | Keh-heh-heh! | Barizogarn only; it identifies him while he is ??? |
| キャハッ / キャハハ | Tee-hee! / Ahaha! | Pumpkina only; same reason |
| 貴方たち、勘違いしてるわね? | You people have the wrong idea, don't you? | Remilia, ch01_main02 and ch02_main02; whole scenes match, incl. 「その誤解を解くためには、戦わなくちゃならないようね。」 -> "It seems I must fight you to clear up that misunderstanding." |
| どうしてそうなるの!? | How does that follow!? | reply to Remilia, both scenes |
| 最初っから言ってくれよ / 先に言ってくれよな! | You should've said so from the start! | Marisa after each mistaken fight: ch00_main02, ch03_main02, ch04_main07; answer 「言ってたけど」 / 「言ったわよ!」 -> "We did." / "We did say so!" |
| 神殿に行かなきゃならなかったぐま! | I was supposed to go to the temple, guma! | Gumako and the flower, ch00-ch03; pays off in ch05_main08 |
| うるさいうるさいうるさい! | Shut up, shut up, shut up! | Louise's catchphrase: ch01_main01, ch04_main11, ch05_main05 |
| みんなでゴールを目指そう! | Let's all head for the goal! | Nanoha, ch01 |
| きっとそうだよ! / 納得するの早いわね。 / 前向きね | I'm sure that's it! / You're easily convinced. / positive | Nanoha and Louise, ch01; "you really are positive" returns in ch05_main00 |
| あれ? わたし、何をしてたんだろう? | Huh? What was I doing? | every freed victim; vary lightly, keep the blankness |
| 他人を困らせる / 邪魔する | give people trouble / get in the way | what the army lives for |
| 面白くなってきた! / 面白そう | This is getting fun! / Sounds fun | Haruhi's reason for everything; Pumpkina says 面白ー! with malice |
| ケーキのためにも | And for the cake! | Saber, ch03 |
| ナス | eggplant | Kurisu's fruit, ch03_main00; Mikuru recalls it in main02 |
| 知らない人 | someone we don't know | ch03_main01 |
| 聖ケシ | the Holy E | Haruhi's silly short form of Eraser Stone, ch04_main08; Illya objects to it. 聖なる消しゴム -> "holy eraser" (Kurisu, main07) |
| ケシケシ、と…… | Rub, rub... | Saber erasing, ch04_main08 |
| 灯台下暗し。 | It is darkest under the lamp. | Nagato, ch04_main01 |
| 狼少女隊 / 狼少年 | a wolf-girl squad / the boy who cried wolf | Remilia and Kurisu, ch05_main00; "crying wolf" must be in both lines |
| 砂糖と塩を入れ替える, バナナの皮, リモコンを隠す, コンセントを抜く | swap the sugar and salt, banana peels, hide the remotes, pull out the plugs | the army's "evil" plans, ch05_main03-04; keep them serious in tone |
| グダグダだ | What a mess. | leader variants, ch05_main06; the same joke for each voice |
| 甘チャン | softies | Negakurai of the heroes, ch05_main08 |
| あきらめない / 諦め | won't give up / give up | ch05_main05 and main08; use one verb throughout |
| 笑顔ある限り / 笑顔でいる限り | as long as we smile / as long as we keep smiling | mission title and Louise in ch05_main08; must echo |
| だが断る。 | But I refuse. | Kurisu, ch05_main08 (internet meme) |
| わたしの第六感がささやいてるわ…! | My sixth sense is whispering to me...! | Student, in nearly every academy map |
| トゥットゥルー♪ | Tutturu♪ | Mayuri; Rin once answers with it by reflex (ch02_main01) |

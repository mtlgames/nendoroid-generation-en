# Polish list

Phase 7 needs every box here ticked. Reviewers' Minor findings and small layout work go in this file.

## Engine and layout (found with the draft build, `tools/draft.py`)
- [ ] Tab labels (`command`, `option` windows: main menu, party, shop, options): the game centres them by counting 16 px
  per character (where it does so is not found yet: `docs/re/text.md` §4c), so English slides off the left edge ("Voice Volume" starts at x -16). Centre them by drawn width.
  `docs/boxes.tsv` already assumes this.
- [ ] Header buttons: "Back" (33 px) touches the next icon at x 430. Move the icons or the label a few pixels.
- [ ] Two-line place names (`area`): the dark band behind the name covers only the first line. Make it two lines high.
- [ ] Dance setup panel: a two-line song title runs over the rule above "High Score". The original does this too. The lint misses
  it: `m2742b3c6_150` is `♪[STR BGM_NAME]`, `docs/boxes.tsv` allows `track` one line, and `madfc2c77_f0` ("A
  Wonderful\nGeneration", `work/qa/draft/detail/dance_menu_06.png`) draws two. `compose.widest` measures each line of a name on
  its own and `batches.width_problems` counts lines before the name is put in. Count the lines and width of the filled-in line,
  keep that title as a test, and measure the panel again after the change.
- [ ] Song titles: "Generation Edit." is dropped from Love-Colored Master Spark and Maiden's Capriccio in the song list
  and save details because it doesn't fit; the credits keep it. Put it back if the list gets a third line or scrolls.
- [x] 13 executable strings are longer than their slot (episode titles, character names in saves). Relocate them.
- [ ] Skill list: names over 158 px must be drawn squeezed to the cell, the widest being Jeweled Sword Zelretch (220 px, 283 with
  " LV 24"). `docs/boxes.tsv` (`skill`) and `compose.ROOMIER` already assume it. The talent row fits since its label is "Talent:".
- [ ] Battle result item names: draw them at 0.75x or move the count right; the row has 152 px at 1x, items reach 201 and gear 218.
- [ ] Target window in battle: enemy names up to 206 px start left of the strip. Widen the strip or check that it reads well.
- [ ] Mission details: values are centred on x 375, so long ones run into their label. "Area" touches Negakurai Labyrinth (180 px);
  "Use Black★Rock Shooter" (233 px), "Mysterious Treasure 0/3" (229 px) and gear as a prize (218 px) overlap theirs. Start
  the values after the label and squeeze them to the rule (x 312-460). `compose.ROOMIER` already assumes it.
- [ ] Place name in the player's room: the label ("Nendoro Academy", "1F Hallway") overlaps the start of the character's speech
  (`work/qa/draft/detail/ndch_room_04.png`). Hide or move it while she talks, then check with a two-line place name.
- [x] l1a1d3e19_610c - Black★Rock Shooter is investigating what caused the attacks - The roundabout phrasing softens her normally direct voice - Probably... That's what I'm trying to find out. That's why I'm investigating the academy...
- [x] lb93d6f66_97a1 - The creature gleefully considers its next prank - "What should I play at next~?" sounds unusually dainty for the crude, swaggering villain - Now then, what kinda trouble should I stir up next? Keh-heh-heh...!
- [x] lb93d6f66_9a94 - Haruhi insists the creature was bluffing - "A load of nonsense" weakens her certainty that it's deliberately lying - Obviously, it was lying! What else could've caused this!?
- [x] lc539b6a4_563e - Louise sees the motionless huntresses - Singular "she" clashes with the group's subsequent defeat and departure - That? They're just standing there in a daze.
- [x] lc539b6a4_57d1 - Millhi suggests Louise offended the huntresses - Match the plural established by the encounter - Perhaps they're upset because you said they were standing there in a daze?
- [x] l1f82c824_7afa - Louise balks at being rushed - Asking how to choose quickly suggests she might choose given enough time, slightly undercutting her declaration that her answer was always decided - Choose, just like that...!?
- [x] le9cef0f7_631b - Mayuri is delighted by Gumako's flower - "Mayushii is so moved" sounds stiff for her dreamy enthusiasm - Wow! What a pretty flower! Mayushii's so touched~! But that's not what she's looking for.
- [x] l92301de5_59c3 - Rin explains why she came to investigate the light - The nested opening sentence slows her otherwise brisk delivery - I came to investigate that strange light I saw a while ago. Then I got attacked out of nowhere, so I thought there might be a connection...
- [x] ld4f0e0e1_cae0 - Rin senses overwhelming power and immediate danger - "This is somebody really dangerous" weakens her alarm at the revelation - Wh-Who is that...!? That power's overwhelming...! We're in serious trouble...!
- [x] l60fcfdca_caa2 - Saber rebukes the stranger for fooling around - "Please be serious!" softens the anger that the stranger immediately delights in - Enough of this nonsense!
- [x] l60fcfdca_d7c4 - Mikuru anxiously wonders what to do about the stranger - "This person" sounds unusually stiff for Mikuru - Fweeeh... Wh-What are we going to do about you...?
- [x] l60fcfdca_e31c - Mikuru eagerly starts tasting the fruit - The plain delivery loses her characteristic drawn-out enthusiasm just before the disastrous taste test - Well then, let's eaaat!
- [x] ld80b6d1e_5c39 - Barizogarn panics over losing and being in trouble - "Oh, nooo!" makes his panic sound more childish than his usual crude bluster - Aw, hell! I looost!!! I'm in for it nowww!!! What do I dooooo!?
- [x] l061b0481_5bbc - Bad children cannot lay hands on the Holy Stone - "Cannot hold" weakens the setup for Isekotts vanishing on contact and Gumako's subsequent explanation - It is said to be a sacred stone that bad children cannot even touch.
- [x] la60c97ec_53a5 - Black★Gold Saw mockingly admires Nanoha's continued bravado - "You've got some nerve" sounds irritated rather than coolly amused - All right? Still putting on a brave face, huh? I'll give you that much.
- [x] lb5ad2579_6f0c - Sakura eagerly agrees with Black★Gold Saw - "You see what I mean!?" anticipates the question in her next line, weakening the comic buildup - Right!?
- [x] l22ecdb5d_639c - Illya objects to Haruhi's ridiculous abbreviation after all their trouble - The literal phrasing dulls her spoiled indignation - We went to all that trouble to get it! You could at least call it by its proper name!
- [x] l832e4a70_4d59 - Arf wonders whether the statue has recovered - "Now it's just a question of whether" sounds unusually stiff for Arf - Now we just gotta see if the [COL SYS_NAM]Smile Statue[COL SYS_DEF]'s back to normal...
- [x] l08f382e4_62f4 - Bysteria screams after her rolling statues - "Statueees" stretches the wrong sound and distracts from the punchline - Waaah!!? My statuuuues!!! Wait for meeeeeeee!!!!!
- [x] ldf935c66_561f - Remilia mocks the opponent's eagerness to fight - "Fight yourself" creates an unintended ambiguity - You're certainly eager for a fight, too. How insufferably hot-blooded.
- [x] le63ffdf0_55fa - Kokurei explains how they exploited the natives - The singular "a native" makes Mayuri and Dead Master's shared involvement sound mutually exclusive - We could not lay a hand on that seal ourselves, so we made use of the natives to set you free. -- kept: the next lines answer "a native"
- [x] l6583337a_4f27 - Mayuri delights in feeling tiny among the enormous leaves - The clipped "It's fun" loses her dreamy delight - What big leaves~ It's like Mayushii and everyone shrank. Isn't that fun~?
- [x] lac90c04a_4ff8 - Fate vows to protect her world herself - The emphatic declaration sounds more like Saber than the usually understated Fate - You're wrong. We'll protect our world ourselves!
- [x] l6c5f1a3c_4ffa - Bysteria needles Fate about her identical double - The measured explanation sounds too much like Kurisu and loses Bysteria's taunting drawl - Two different worlds, and you look exactly alike... You have to admit, that's awfully strange, don't yooou?
- [x] l6bc58244_6353 - Mayuri suggests returning home for a while - "Why don't we" implies Mayuri intends to return, although she stays behind with the search party - Then~... Why don't you try going home for a little while?
- [x] l632f1abe_5769 - Gumako rallies the five remaining heroes - The ordinary ending loses the mascot's stretched-out enthusiasm at a moment when morale matters - Okaaay! Let's do our best, gumaaa!
- [x] leeb15256_6020 - Fate refuses to rest any longer - The passive construction sounds stiff for her direct, determined voice - [COL SYS_CHR]Negakurai[COL SYS_DEF]'s going to show us the way, right? I've rested long enough.
- [x] lbd248732_b7fb - Haruhi mocks the four bosses being lumped together - The second sentence blunts the joke about their demotion to common enemies - Heh. They've finally lumped you all together. Now you're officially small fry!
- [x] l3bb66f0a_9c41 - Remilia dismisses Kokurei's empty threat - Overly literal phrasing weakens her aristocratic condescension - Do try to make threats you can actually carry out.
- [x] laf99ed9a_9560 - Rin denies coming specifically to fight - The polite phrasing sounds too much like Rider's preceding variant - "Oh, come on. We didn't come all this way just to fight you."
- [x] laf99ed9a_a48b - Kurisu vows to avert that outcome - The formal declaration loses some of her characteristic precision and determination - "I'll find a way to avoid that outcome. No matter what."
- [x] lb2320037_4d12 - Negakurai screams in disbelief at her defeat - The extended ellipsis makes her anguish read like a prolonged pause - "WHYYYY...!!!!!"
- [x] l875b0605_6caa - Bysteria indignantly refuses pity after losing - “The loser needs no pity” sounds unusually solemn for her - I don't need your pity just because I lost! Go on, get moving!!
- [x] l646595f9_6b7c - Isekotts follows his first curse with another - Two consecutive variations of “Damn it” weaken the escalation - I can't believe it... To HELL with this!!!
- [x] l9a082c50_7e95 - Negakurai awkwardly congratulates the party - “For now” suggests the congratulations are temporary - Anyway... Congratulations on clearing it.
- [x] lb56a1959_4e02 - Maybe she's just clumsy rather than unlucky - The blunt verdict loses the student's hesitant aside after the sixth-sense prediction - She says she tripped on the stairs just now. Maybe she's just clumsy, not unlucky...
- [x] l9d238c70_5758 - The student promises she'll be different this time - "You'll find me a whole different opponent" sounds stiff for the school rival's spirited rematch - I may have lost last time, but just you wait! I've gotten a whole lot stronger!
- [x] ld501491a_5143 - The Matador regrets failing to seize victory - "It is frustrating" feels detached after his emphatic vow to win - It stings to have victory slip through my grasp...
- [x] l0fdd103e_5243 - Mannekaiser repeatedly proclaims his supremacy over the mannequin world - Trimming the repetitions slightly weakens the absurdity of his boast - I am number one in the mannequin world!! I am the greatest mannequin of all, the emperor of the mannequin world!! My name is Mannekaiser!!
- [x] la2ce560f_5708 - Grudgingly gives up for today - The Sexy Lady loses her condescending air in defeat - I lost... I'll let you keep the place for today. But someday, I'll get myself a new home!!
- [x] l509fcbc1_4e5e - Demands the party take responsibility for the Boss's sulking - The Crew's scolding sounds stiff compared with their surrounding dialogue - You got the Boss into this funk, so go snap her out of it!
- [x] l2be96de1_530f - Wants to be left alone - "Stay out of my way" sounds combative when the Boss is withdrawing into self-pity - so leave me alone!
- [x] ma8901b5a_160 - A quiet sigh - "Phew" gives Nagato an unusually expressive sense of relief - Haa...
- [x] m93e64502_20 - Louise announces her attack - Identical to Nanoha's buoyant battle cry, losing Louise's commanding edge - Here I come! Get ready!
- [x] m5c97f0dc_60 - Arf steels herself for Fate's sake - "I'm doin' my best" sounds like a progress report and softens her determination - For Fate! I'm givin' it everything I've got!
- [x] m852c84ad_50 - Kurisu accidentally slips into internet slang and corrects herself - The appended "lol" makes the slip feel deliberate rather than instinctive - Here I goez! ...I mean, here I go!
- [x] lf56e07db_624e - Louise questions what Illya means by victory - “Of what?” sounds as though she's forgotten which competition they're in - What do you mean, "champion"?
- [x] m2742b3c6_2d0 - まぁまぁ上手く踊ることができた! - "Managed to dance fairly well" sounds overly tentative for positive feedback. - You danced pretty well!
- [x] m2742b3c6_2e0 - けっこう上手く踊ることができた! - Remove the awkward "managed to" and distinguish this higher grade more clearly. - You danced really well!
- [x] m2742b3c6_330 - リプレイを再生しますか? - "Play the replay" sounds repetitive and differs from the Watch Replay command. - Watch the replay?
- [x] mf8c3e138_50 - 「[STR SKILL_NAME]」がLv[NUM LEVEL]になった! - Missing quotation marks around the skill name, inconsistent with the preceding result message and punctuation rules. - raised "[STR SKILL_NAME]" to LV [NUM LEVEL]! -- kept: the quotation marks are already there, and the suggestion has no subject
- [x] mea0a058d_4c0 - 「ねんど広場背景エリア00」 means Nendo Plaza Background Area 00 - Omits "Area" from the location label - Nendo Plaza Background Area 00
- [x] mea0a058d_5b0 - 「ネガクライ城・失われた玉座」 identifies the castle and its Lost Throne - The missing separator makes the location name awkward to parse - Negakurai Castle\nLost Throne
- [x] m74609667_80 - 「※装備中の一部装備品を解除しました」 means some currently equipped gear was automatically removed - “Any you wore” sounds awkward and loses the separate warning - Some downloadable content failed to load. Some gear can no longer be used.\n* Affected gear was unequipped.
- [x] m74609667_90 - 「※受注中の一部ミッションをリタイアしました」 means some accepted missions were automatically abandoned - “You had to give up” obscures the completed system action - Some downloadable content failed to load. Some missions can no longer be played.\n* Affected missions were given up automatically.
- [x] m74609667_c0 - 「※マップ「[STR STAGE_NAME]」開放必須。」 explicitly requires unlocking a map - Restore “map” for clarity and consistency with m74609667_70 - Mission loaded. Now playable:\n'[STR PACK_NAME]'\n* You must have unlocked the\nmap "[STR STAGE_NAME]".
- [x] m9ee71d34_d0 - 「HP、状態異常、戦闘不能を回復します」 restores HP, cures ailments and revives KO'd allies - "Recover from HP loss" sounds unnatural - All allied Attackers regain HP. Cures ailments and KO.
- [x] mff3a8f60_400 - 「所持」 indicates quantity owned - Use the established menu label "Own" for consistency - Own [NUM ITEM_NUM]([NUM EQ_NUM]) -- kept: "Own" does not fit the 80 px cell
- [x] mb2cffb7d_f0 - 「何をしてあそぶ?」 asks which game to play - "Play what?" sounds like a puzzled response rather than a menu prompt - Which game?
- [x] mb2cffb7d_1d0 - 「ミニゲーム終了」 exits the minigame - "End Game" could suggest quitting the entire game - Quit
- [x] l5a2c3649_56e2 - 「運が悪いというより、ドジなだけじゃ…」 tentatively suggests clumsiness rather than bad luck - The English turns the aside into a firm assertion and joins two sentences with a comma - She says she tripped on the stairs just now. Maybe she's just clumsy, not unlucky...
- [x] lbcd5afa9_5da5 - 「軽い気持ちで」 means treating it lightly - "on a casual whim" sounds stiff for Bysteria's shrill outrage - For starters!? How DARE you talk about smashing my precious statue like it's no big deal!
- [x] l1e32d80d_4f9a - 「敵の大将もいるってことだね」 completes Millhi's thought about the enemy leader's whereabouts - The English fragment is awkward across the speaker change - So their big boss is holed up there too, huh?
- [x] lc72da7ab_5095 - 「仲間を解放してもらいに来た」 means she came to ask them to release her friends - "I came to have you free" sounds stilted - I came to ask you to free our friends. The ones you've been possessing and controlling.
- [x] le4719648_4cd6 - 「あなたもそう思わない?」 asks whether the listener agrees - "Do you not think so, too?" is unnecessarily cumbersome - Don't you think so, too...?
- [x] m6d33c3f6_fb0 - 黒装束(忍衣装), black ninja clothing - Parenthetical reads like an internal classification - Black Ninja Garb
- [x] m6d33c3f6_fc0 - 黒装束(忍衣装)　1, black ninja clothing variant 1 - Same awkward parenthetical - Black Ninja Garb 1
- [x] m6d33c3f6_fd0 - 黒装束(忍衣装)　2, black ninja clothing variant 2 - Same awkward parenthetical - Black Ninja Garb 2
- [x] mc21ba42d_250 - 「青ネコのビキニ・下」 Blue cat bikini bottom - “Bikini Pants” sounds unnatural in American English and differs from the other bikini labels - Blue Cat Swim Bottoms -- kept: "Bikini Pants" is the glossary's term, and the suggestion does not fit the whole set
- [x] mc21ba42d_570 - 「赤ネコのビキニ・下」 Red cat bikini bottom - Same wording issue - Red Cat Swim Bottoms -- kept: as mc21ba42d_250
- [x] mc21ba42d_580 - 「緑ネコのビキニ・下」 Green cat bikini bottom - Same wording issue - Green Cat Swim Bottoms -- kept: as mc21ba42d_250
- [x] mae3ddd64_20 - 「石化の魔眼を封じる」 means sealing the Mystic Eyes of Petrification - Missing definite article - A mask to seal the Mystic Eyes of Petrification. Rider only.
- [x] mae3ddd64_c0 - 「にゃん」 is the catlike sentence ending "nyan" - The quoted sound loses its final consonant - Ultimate moe gear! You'll want to end sentences with "nyan"!
- [x] mae3ddd64_6d0 - 「日よけはもちろん、ファッションとしても使える」 means both practical sun protection and fashionable headwear - "Of course" makes the description unnecessarily awkward - A stylish cap that keeps the sun off, too.
- [x] mae3ddd64_850 - 「素顔を闇に隠す、忍びの者専用マスク」 means a ninja mask that conceals the face in darkness - "A mask just for ninja" sounds awkward - A ninja's mask that shrouds your face in darkness.
- [x] m71c189d2_30 - 「魔力で編まれた頑丈な鎧」 means sturdy armor woven from magic - "An outfit of sturdy armor" is unnatural - A suit of sturdy armor woven from magic. Saber only.
- [x] m71c189d2_1c0 - 「可愛さを十分に引き立てる」 means bringing out the wearer's cuteness - "Brings out the cute" reads awkwardly - A cosplay maid outfit for maximum cuteness. Mikuru only.
- [x] m71c189d2_2a0 - 「馬と共に荒野を走る」 describes riding across the wilderness - "Riding the wilds with her horse" is unidiomatic - A cowgirl's outfit for riding across the open range.
- [x] m71c189d2_690 - 「魔法のカボチャから作られていて」 means made from a magical pumpkin - The material is less clear in English - Pumpkina's outfit. Made of magic pumpkin, yet surprisingly tough.
- [x] m71c189d2_10d0 - 「暗い所で出会いたくない!」 means you wouldn't want to encounter one in the dark - "Meet it" awkwardly refers to the outfit - A spooky mummy outfit. Imagine seeing that in the dark!
- [x] m314f77c6_40 - 「大多数との戦闘用」 means designed for fighting large groups - "Great numbers of foes" sounds stiff - A machine gun designed for taking on hordes of enemies.
- [x] m314f77c6_90 - 「熱風から髪をいたわる温風まで」 means adjustable from hot blasts to gentle warmth - "Adjusts from scorching to hair-friendly" is awkward - A modified hair dryer with settings from gentle to scorching.
- [x] m314f77c6_140 - 「冷奴も一瞬で粉々にする」 means it can instantly pulverize chilled tofu - Adds a first-person accident and loses the gun's mysterious quality - A strange soy sauce gun. Blasts chilled tofu to bits!
- [x] m314f77c6_200 - 「反則級」 means so powerful it feels like cheating - "Unfairly good" undersells the joke - A rapid-fire grenade launcher so strong it feels like cheating.
- [x] m4c0f1293_b0 - 「HPを全回復する」 explicitly restores all HP - "Revives a KO'd ally fully" is awkward and less precise - Cake by the world's best patissier. Revives 1 ally at full HP.
- [x] m4c0f1293_370 - 「幻の宝石」 means a rare, elusive jewel - "Phantom jewel" suggests something incorporeal, and "or other" sounds dismissive - An elusive jewel said to exist in another dimension.
- [x] m892ee6e4_140 - 「殴ってよし、食べてよし」 means equally good for punching and eating - "Hit or eat" sounds awkward and loses the playful rhythm - Big donut gloves. Throw a punch, then take a bite!
- [x] m892ee6e4_150 - 「殴ってよし、食べてよし」 repeats the donut joke - Keep the punchline consistent - Big donut gloves. Throw a punch, then take a bite! (Cream)
- [x] m892ee6e4_160 - 「殴ってよし、食べてよし」 repeats the donut joke - Keep the punchline consistent - Big donut gloves. Punch, then munch! (Chocolate)
- [x] md30ded15_60 - 「鬼といえばコレ!」 identifies the quintessential oni weapon - "Think oni, think this!" reads like a calque - An oni's weapon of choice! Heavy, but packs a punch.
- [x] md30ded15_a0 - 「一騎当千」 means taking on a thousand foes single-handedly - "Match a thousand" feels unfinished - An old general's favorite. Master it and face 1,000 foes!
- [x] md30ded15_1c0 - 「木を丸く削って」 describes wood carved into a round staff - "A staff of rounded wood" is unnatural - A round wooden staff that martial artists wield with ease.
- [x] m0ddcbbc7_210 - 「魔法使いといえばコレ!」 calls the broom a witch's quintessential accessory - Repeating "broom" makes the English tautological - Marisa's exclusive broom. What witch would be without one?
- [x] mdda77f7c_30 - 「究極の斬撃」 means the ultimate slash - The sword's defining superlative is lost - Saber only. A holy sword that unleashes the ultimate light slash.
- [x] mdda77f7c_1f0 - 「重量と遠心力」 refers to weight and centrifugal force - "Its weight and swing hit hard" is vague and awkward - A curved, single-edged sword. Its heft adds force to each cut.
- [x] m1af7dd9a_c30 - 眠り状態になる確率が半減する - “The Asleep ailment” sounds unnatural in English. - Halves the chance of falling Asleep. -- kept: part of a series that words every ailment this way
- [x] m1af7dd9a_c50 - 眠り状態を無効化する - Same awkward construction. - Prevents the wearer from falling Asleep. -- kept: part of a series that words every ailment this way
- [x] m1af7dd9a_c70 - 眠り状態になる確率が倍になる - Same awkward construction. - Doubles the chance of falling Asleep. -- kept: part of a series that words every ailment this way
- [x] m1af7dd9a_f10 - 精神攻撃のダメージがダウンし、状態異常が起きにくくなる - “Hit softer” is awkward for a damage reduction effect. - Mental attacks do less damage and cause ailments less often.
- [x] mc736b02a_120 - 「仲良くゴールに向かって」 means to head for the goal amicably - "together like good friends" sounds stiff - The goal's just ahead! Everyone, play nice and head for the goal together.
- [x] mc736b02a_240 - 「いるそうです」 indicates hearsay - The English presents the report as confirmed fact - I hear some scoundrel is harming the Holy Tree in Nendoro Forest! Someone, find them!
- [x] mc736b02a_2d0 - 「聖石と呼ばれる、不思議な石」 means a strange stone called the Holy Stone - The misplaced comma makes the name sound like an afterthought - They say Nendoro Cave holds a strange stone called the Holy Stone.
- [x] mc736b02a_3c0 - 「魔法使い風の人から、絡まれてしまいました」 means someone who looked like a wizard accosted the speaker - "some wizard type" sounds awkward - I was looking for the Holy Stone in the cave when someone dressed like a wizard started hassling me...
- [x] mc736b02a_4b0 - 「どうか救いたまえーー!」 is a drawn-out, dramatic plea - The English loses the exaggerated delivery - Something's amiss in the temple!? O god! Pleeease save Nendoro World!
- [x] mc736b02a_540 - 「至急、調査してください!!」 requests an urgent investigation - "check it" undersells the request - A castle reeking of evil was found under the Real Forest! Please investigate at once!!
- [x] mc736b02a_5a0 - 「頑張ってください!」 cheers on the fighters - "Please do your best!" sounds like an instruction - I heard there are people fighting the Negakurai Army. I'm rooting for you!
- [x] mc736b02a_630 - 「みんなの笑顔が戻ってくることを」 expresses a heartfelt wish - "We're wishing" sounds awkward here - To all of you out there fighting... We hope everyone's smiles will return.
- [x] mc736b02a_840 - 「学園内で」 means at the academy - "in school" is inconsistent with the parallel request at mc736b02a_6f0 - Skeletons are running wild at the academy! Somebody, please teach them a lesson.
- [x] mc736b02a_cc0 - 「前回は敗北したが、今回こそは負けん」 is a defiant promise - "Last time I met defeat" sounds stilted even for the captain - You bested me last time, but I'll not lose again. Once more, we duel!
- [x] mc736b02a_e10 - 「発生したそうだ」 indicates hearsay - The request presents the corridor's appearance as confirmed and loses the formal tone - I hear an endless corridor has appeared in the cave. Who dares explore it?
- [x] mc736b02a_f00 - 「プライドをかけた」 stakes the Matador's pride - "Our pride" unnecessarily speaks for the challenger too - O strong one, I have perfected my art. I stake my pride on one last duel.
- [x] mc736b02a_1230 - 「今回は一味違うわ…! 絶対に負けない!」 expresses determination to win this time - "I will never lose!" sounds odd immediately after admitting repeated defeats - I've lost every time so far, but this time I'm different...! I WON'T lose!
- [x] mc736b02a_12f0 - 「救助してもらえますか?」 explicitly requests a rescue - "Can you help?" loses the specific request - A Nendoro Academy student may have entered Negakurai Castle. Can you rescue them?
- [x] mc736b02a_1480 - 「様々なマネキンたち」 means various kinds of mannequins - "Mixed mannequins" sounds unnatural - Beat a mix of mannequins in back-to-back battles!
- [x] mc736b02a_1770 - 「すぐ逃げてしまうので、速攻で仕留めよう!」 urges a quick defeat - Make the combat advice explicit - The sisters flee!\nBeat them fast for\n3 secret scrolls!\n* [COL SYS_NAM]Downloadable\nContent[COL SYS_DEF]
- [x] m81038ec6_80 - 「ハチの巣ショット」 plays on riddling someone with bullet holes - Literal “Honeycomb Shot” loses the English equivalent of the joke - Swiss Cheese!
- [x] m3d9773a5_b0 - 「ヤル気」状態にします means applying the Motivated buff - “Makes one allied Attacker Motivated” sounds stiff - Leaves one allied Attacker Motivated.
- [x] m3d9773a5_140 - 「じっくり煮物」 emphasizes slow cooking - “Simmered Stew” loses the contrast with Quick Stir-Fry - Slow Simmer
- [x] m3d9773a5_2d0 - 「ヤル気」状態にします applies the Motivated buff - “Grants Motivated” is awkward English - Restores crystals and leaves one allied Attacker Motivated.
- [x] mf423b4dd_180 - 「ゼロの覚醒」 means Zero's awakening - “Zero Awakening” reads like a numerical modifier - Zero Awakens
- [x] m55dc7802_1b0 - 「涼宮ハルヒの憂鬱」音声収録協力 means voice recording assistance for the series - Single quotes conflict with the punctuation rules, and “Recording Assistance” loses the voice-specific credit - "The Melancholy of Haruhi Suzumiya" Voice Recording Assistance
- [x] l4b115641_6d43 - Three stolen Student IDs to recover in total - Saying the rabbits still have three conflicts with subsequent progress reminders - The [COL SYS_NAM]Wild Rabbits[COL SYS_DEF] stole three [COL SYS_NAM]Student IDs[COL SYS_DEF] in all. Please get them back for me.
- [x] l8745facd_4a1 - Treasure found with inventory full - “Obtained” contradicts the capacity warning and differs from the earlier equivalent message - Found [STR TREASURE_NAME]...\nBut you can't carry\nany more of this item!
- [x] ld501491a_5239 - The Matador vows to keep improving - “Go on” and “further still” are redundant, weakening the solemn declaration - I shall continue to hone my skills.
- [x] lb5ad2579_6f6d - Sakura seeks sympathy for being unable to resist the cake - The cumbersome phrasing weakens her increasingly desperate attempt to justify herself before Nagato shuts her down. - Surely you can understand why I couldn't help myself once [COL SYS_CHR]Illya[COL SYS_DEF]-chan told me about it!?
- [x] m39fcf888_70 - Mayuri welcomes the player and invites them to stay awhile - "Take it easy!" sounds like a farewell and weakens her dreamy hospitality - Welcome to Mayushii's room! Make yourself at home~!
- [x] l04015110_63ae - Mayuri realizes the two of them will rescue the victims - "Mayushii and friends" suggests a larger group before Rin joins - Set them free...! You mean you and Mayushii are going to rescue them!
- [x] l144082e7_6f18 - Gumako asks whether she should look into the monster's eyes - First-person phrasing loses her childlike self-reference - So Gumako just has to look into your eyes, guma...?
- [x] l3d6f5a08_545c - Gumako still doesn't understand what the Negakurai Army is - Another brief slip into ordinary first-person speech - The [COL SYS_NAM]Negakurai Army[COL SYS_DEF] again, guma? Gumako has no idea what that is, guma.

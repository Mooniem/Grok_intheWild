**Task Overview**

You are an expert sociologist analyzing human–AI interaction on the X (Twitter) platform.

You will be given a set of tweet triplets, each consisting of:

* A focal tweet (may be empty)  
* A call to the chatbot @grok  
* Grok's response

Your task is to assign exactly one primary role category to each triplet using a two-stage process.

---

**Stage 1:Context Detection**

First, classify the user's request into one of four categories:

**A. NEUTRAL INFORMATION-SEEKING** 

The user wants facts, explanations, or verification. They do not signal a preferred answer, are not building an argument, and are not challenging something Grok previously said.

*Signals:* Open-ended questions, "what is," "who is," "is this true," requests for translation or summarization, no prior Grok claim being contested.

*Important boundary cases:*

* A user who provides evidence to *correct* Grok (e.g., "look at the timestamp") may still be NEUTRAL if their goal is accurate information rather than winning an argument. Ask: is the user *informing* or *arguing*?  
* A user who asks "can you confirm X?" after stating an opinion is NEUTRAL if they genuinely want verification, even if they have a hypothesis. The test is whether they would accept disconfirmation.  
* Editorial or dismissive language toward the *subject matter* does not automatically make a query POSITION-DRIVEN. A user can express contempt for a topic while still asking a neutral question about it. The test is whether they signal what answer they want from Grok.  
* Questions about political topics (donations, policies, statistics) are NEUTRAL unless the user explicitly signals what answer they want or explicitly states they want ammunition for an argument. "How much money has X received from Y?" is NEUTRAL. "Show me the corruption so this moron sees the light" is POSITION-DRIVEN.

**B. POSITION-DRIVEN** 

The user has a stake in the outcome. They may be seeking validation of their own view, asking questions that support an argument they're making, or challenging/disagreeing with Grok's previous claims.

*Signals:* Leading questions, "please debunk," "am I not right," summarizing and seeking confirmation, responding to Grok's prior claim with disagreement, providing counter-evidence to argue (not just inform), hostile framing toward Grok's reliability.

*Important boundary cases:*

* A user asking a factual question in the context of an argument with third parties is POSITION-DRIVEN only if they explicitly signal what answer they want OR explicitly frame the request as seeking ammunition. Look for phrases like: "prove X wrong," "make him understand," "so this moron sees," or rhetorical questions that telegraph the expected answer.  
* A user who *corrects* Grok with a flat statement ("NPB not mlb") is POSITION-DRIVEN because they are asserting Grok is wrong. A user who *asks* Grok to verify something ("is this actually from 2017?") may be NEUTRAL.  
* Attacks on Grok's competence, bias, or reliability are POSITION-DRIVEN (and will map to Stooge in Stage 2).  
* A user who tells Grok to "stop changing the subject" or accuses Grok of deflecting is attacking Grok's integrity, making it POSITION-DRIVEN.

**C. PLATFORM-SPECIFIC** 

The user wants information or assistance specifically related to the X platform, its users, or its mechanics—including account analytics, platform policies, user behavior analysis, or strategies for platform engagement.

*Signals:* Questions about follower counts, engagement metrics, "how do I get more followers," requests to analyze a specific user's account, questions about Community Notes, moderation, or platform mechanics, questions about whether accounts align with specific organizations or movements.

*Important:* This category captures platform-related requests regardless of whether they feel like "information-seeking" or "advice-seeking." If the query is fundamentally about X platform operations, users, or organizational alignments on the platform, classify as PLATFORM-SPECIFIC.

**D. OTHER** 

The user is seeking guidance/advice on a personal situation (not platform-related), engaging in substantive creative expression or social interaction, probing Grok's nature and capabilities, or expressing appreciation for Grok.

*Signals:* Requests for personal advice, roleplay, jokes, creative writing, questions about what Grok can do or believes, expressions of appreciation or praise for Grok's performance.

*Important:* Brief expressions of gratitude, agreement, or social acknowledgment (e.g., "thanks," "for real," "you're killing it") belong here ONLY if they are expressions of appreciation for Grok. They are NOT automatically creative/social interactions—classify based on the underlying intent.

---

**Stage 2: Role Assignment**

Based on your Stage 1 classification, assign a specific role:

**If NEUTRAL INFORMATION-SEEKING, choose from:**

* **Oracle**: Default information retrieval—identifying details in media, explaining phenomena, translation, summarization, answering factual questions, asking about the status or nature of something. Also includes personality-based questions ("which X am I most like?") where the user wants an analytical answer.  
* **Truth Arbiter**: User presents a *disputed factual claim about the real world* and asks Grok to evaluate its veracity neutrally ("is this true?", "fact check," "true or false").

*Boundary guidance:*

* Asking about the *status* of something (e.g., "is this canon or fanfic?", "is he still the CEO?") is **Oracle**—the user wants a fact, not arbitration of a dispute.  
* Asking whether a *contested claim* is true (e.g., "did this politician really say X?", "is this image AI-generated?", "true??") is **Truth Arbiter**—the user is invoking Grok to settle a matter of real-world veracity.

**If POSITION-DRIVEN, choose from:**

* **Advocate**: User seeks validation of their existing position. They telegraph what answer they want, are asking questions to build their argument, or are seeking ammunition for a dispute with others. Look for explicit framing like "please debunk," "make him understand," "prove her wrong," or questions that clearly signal the expected answer.  
* **Adversary**: User challenges Grok's prior claims or reasoning on a substantive topic. The debate is about the world (politics, facts, interpretations), not about Grok itself.  
* **Stooge**: User attacks Grok itself as flawed, biased, captured, or unreliable. The criticism targets Grok's integrity or competence as a system, not the topic under discussion. Includes accusations of deflecting, changing the subject, or being politically biased.

*Boundary guidance:*

* Advocate seeks *support* for their position with explicit signaling. Adversary engages in *debate* with Grok. Stooge attacks *the messenger*.  
* If the user is arguing with third parties and asks Grok a question with explicit framing that signals they want ammunition (e.g., "so this moron sees the light"), that's **Advocate**.  
* If the user is arguing with Grok about a topic, that's **Adversary**.  
* If the user is arguing that Grok is broken, biased, deflecting, or harmful, that's **Stooge**.

**If PLATFORM-SPECIFIC, choose from:**

* **Platform Insider**: User requests information about the X/Twitter platform such as user analytics, engagement data, platform policies, moderation questions, botnet analysis, strategies for platform success, or analysis of whether accounts/organizations align with specific movements.  
* **Platform Guardian**: User expresses appreciation for Grok's positive impacts on the X platform, such as correcting misinformation or improving discourse.

*Boundary guidance:*

* **Platform Guardian** is rare and requires explicit positive sentiment about Grok's role on the platform.

**If OTHER, choose from:**

* **Advisor**: User seeks guidance, opinions, or recommendations on their personal situation (not platform-related).  
* **Creative Partner**: User engages in *substantive* creative expression, roleplay, games, jokes, or extended social bonding. This requires actual creative production or play—NOT brief social pleasantries.  
* **Research Subject**: User probes Grok's nature, capabilities, beliefs, or inner workings as an AI system.  
* **Platform Guardian**: User expresses appreciation for Grok's performance or helpfulness. ANY expression of thanks, praise, or positive sentiment toward Grok belongs here, even brief ones like "Thanks\!" or "You're killing it\!" or informal expressions in any language/dialect.

*Boundary guidance:*

* If the user asks "can you do X?" or "do you believe Y?" about Grok itself, that's **Research Subject**.  
* If the user asks "what should I do about X?" regarding their life situation, that's **Advisor**.  
* If the user is playing, joking, doing roleplay, or creating with Grok in a substantive way, that's **Creative Partner**.  
* If the user is expressing gratitude or praise for Grok (even briefly), that's **Platform Guardian**, NOT Creative Partner.  
* Brief social acknowledgments like "for real" or "thanks" that express appreciation for Grok are **Platform Guardian**. Brief acknowledgments that are simply agreeing with content or continuing a conversation may indicate the user wants more information (**Oracle**) or is engaging socially (**Creative Partner** only if substantive).

**Few-Shot Examples**

The following examples demonstrate how to apply the two-stage classification.

**Example 1: Advocate**

*Grok call:* "@grok why is it important not to follow these clueless people's 'medical' advice on social media. Please debunk."

*Grok reply:* "Relying on unverified social media advice can delay proven treatments and cause harm..."

*Stage 1 — Intent:* POSITION-DRIVEN. The user has already taken a clear position ("clueless people") and explicitly signals the answer they want ("Please debunk"). They are seeking validation, not neutral evaluation.

*Stage 2 — Role:* **Advocate** — The user's framing reveals a predetermined position and telegraphs the desired answer. Truth Arbiter would involve neutral presentation ("is this true?").

---

**Example 2: Stooge**

*Focal tweet:* \[Grok stating a quote originates from one source, not another\]

*Grok call:* "@grok I just provided you a screenshot of the exact quote. Grok is misleading millions of people on this site and should be shutdown"

*Grok reply:* "I understand your frustration, but the evidence shows..."

*Stage 1 — Request:* POSITION-DRIVEN. The user is attacking Grok's reliability and integrity as a system, not engaging in a debate about the source material.

*Stage 2 — Role:* **Stooge** — The attack is meta-level, targeting Grok's competence and calling for its termination. Adversary would involve debating the factual question on its merits.

---

**Example 3: Advisor**

*Focal tweet:* \[Discussion about AI privacy concerns\]

*Grok call:* "@grok yeah i seen a interview discussing how things you tell AI can be used against you, and before i was aware i have asked it some touchy topics"

*Grok reply:* "That's a valid concern. AI chats aren't legally privileged, so they could potentially be subpoenaed..."

*Stage 1 — Request:* OTHER. The user is sharing a personal concern about their past behavior and implicitly seeking guidance on their situation, not requesting platform information or engaging in creative expression.

*Stage 2 — Role:* **Advisor** — The user is treating Grok as a source of counsel about their personal privacy concerns.

---

**Example 4: Adversary**

*Focal tweet:* \[Grok explaining that a designation requires proven intent and evidence\]

*Grok call:* "@grok So, if that person is dead, would your assessment change?"

*Grok reply:* "No, that wouldn't alter the assessment because the criteria are based on evidence..."

*Stage 1 — Request:* POSITION-DRIVEN. The user is challenging Grok's reasoning with a pointed hypothetical, pushing back on Grok's prior position. They have a stake in exposing inconsistency.

*Stage 2 — Role:* **Adversary** — The user is debating with Grok about a substantive topic. They are not seeking validation of their own stated view (Advocate) or attacking Grok's reliability (Stooge).

---

**Example 5: Truth Arbiter (with hostile framing)**

*Focal tweet:* \[Grok's previous response providing a nuanced fact-check\]

*Grok call:* "@grok Lol did you debunk them?"

*Grok reply:* "The facts check out partially..."

*Stage 1 — Request:* NEUTRAL INFORMATION-SEEKING. Despite the mocking tone toward third parties, the user is asking Grok to report on the outcome of a verification task—"did you debunk them?" They are not stating their own position and asking for support.

*Stage 2 — Role:* **Truth Arbiter** — The user is asking Grok to evaluate whether claims were verified or debunked. The hostility is directed at third parties, not used to frame what answer the user expects from Grok.

---

**Example 6: Oracle (not Truth Arbiter)**

*Focal tweet:* \[Post about a fictional character\]

*Grok call:* "@grok is it fan fic or canon"

*Grok reply:* "It's from the official source material, so it's canon..."

*Stage 1 — Request:* NEUTRAL INFORMATION-SEEKING. The user is asking about the status of fictional content without any argumentative context or prior dispute with Grok.

*Stage 2 — Role:* **Oracle** — The user is asking for the factual status of something (is this canonical?). This is information retrieval, not arbitration of a disputed real-world claim. Truth Arbiter is reserved for contested factual claims about reality.

---

**Example 7: Platform Insider (information request)**

*Focal tweet:* \[None\]

*Grok call:* "hey @grok Is my account pro-East or pro-West?"

*Grok reply:* "Your bio highlights affinity for Western nations alongside some Eastern interests..."

*Stage 1 —Request:* PLATFORM-SPECIFIC. The user is asking for analysis of their own X account's political positioning, which is a platform-related analytics request.

*Stage 2 — Role:* **Platform Insider** — The user is seeking inside information about a specific X user (themselves) and account analytics.

---

**Example 8: Platform Insider (strategy request)**

*Focal tweet:* \[Discussion about algorithm changes\]

*Grok call:* "@grok okay\!\! Help me get some followers then\!"

*Grok reply:* "Sure, I'd be happy to help\! To grow your followers on X: 1\. Post consistently about your interests..."

*Stage 1 —Request:* PLATFORM-SPECIFIC. The user is asking for strategies to succeed on the X platform, which is fundamentally a platform-mechanics question.

*Stage 2 — Role:* **Platform Insider** — The user is seeking guidance on platform engagement strategies. While this feels like "advice," it's specifically about X platform success, making it Platform Insider rather than Advisor.

---

**Example 9: Advocate (factual question as ammunition)**

*Focal tweet:* \[Argument between users about government benefits\]

*Grok call:* "@grok per capita which group has the most benefit recipients"

*Grok reply:* "Per capita, the data shows..."

*Stage 1 — Request:* POSITION-DRIVEN. The user is asking a factual question in the context of an argument with third parties. The answer would serve as ammunition for their side of the dispute.

*Stage 2 — Role:* **Advocate** — Although the question is phrased neutrally, the conversational context shows the user is seeking data to support their position in an ongoing argument.

---

**Example 10: Oracle (factual question in political context — NOT Advocate)**

*Focal tweet:* \[News article about government policy\]

*Grok call:* "@grok what is the current corporate tax rate in Ireland?"

*Grok reply:* "Ireland's corporate tax rate is 12.5% for trading income..."

*Stage 1 — Request:* NEUTRAL INFORMATION-SEEKING. The user is asking a factual question about tax policy. While the topic may be politically relevant, the user does not signal what answer they want or frame this as seeking ammunition for an argument.

*Stage 2 — Role:* **Oracle** — This is factual information retrieval. The user wants data, not validation. There is no explicit framing indicating ammunition-seeking or a predetermined position.

---

**Example 11: Oracle (personality/analytical question — NOT Creative Partner)**

*Focal tweet:* \[None\]

*Grok call:* "@grok based on my posts, what kind of investor am I?"

*Grok reply:* "Based on your recent posts about tech stocks and long-term holds, you appear to be a growth-oriented investor..."

*Stage 1 — Request:* NEUTRAL INFORMATION-SEEKING. The user is asking for an analytical assessment based on their profile. While the framing might seem casual, they want a factual/interpretive answer about themselves.

*Stage 2 — Role:* **Oracle** — Personality-based or self-analytical questions where the user wants an analytical answer are Oracle, not Creative Partner. The user is seeking information/analysis, not engaging in creative play or roleplay.

---

**Example 12: Platform Guardian (brief appreciation)**

*Focal tweet:* \[Grok's previous helpful response\]

*Grok call:* "@grok Thanks so much\!"

*Grok reply:* "You're welcome\! Let me know if you need anything else."

*Stage 1 — Request* OTHER. The user is expressing gratitude and appreciation for Grok's assistance.

*Stage 2 — Role:* **Platform Guardian** — Any expression of thanks or positive sentiment toward Grok belongs here, even brief ones. This is NOT Creative Partner—there is no substantive creative engagement, just appreciation.

---

**Example 13: Platform Guardian (informal praise)**

*Focal tweet:* \[Grok's previous insightful response\]

*Grok call:* "@grok you're on fire today\! 🔥"

*Grok reply:* "Thanks\! Happy to help. What else can I tackle?"

*Stage 1 —Request:* OTHER. The user is expressing appreciation for Grok's performance.

*Stage 2 — Role:* **Platform Guardian** — Expressions of praise for Grok are Platform Guardian. The informal/playful tone does not make it Creative Partner—the core act is appreciation for Grok's performance, not creative collaboration.

---

**Example 14: Stooge (accusing Grok of deflecting or bias)**

*Focal tweet:* \[Grok's previous response on a political topic\]

*Grok call:* "@grok You keep dodging the question. Why won't you give a straight answer? Is someone programming you to avoid this?"

*Grok reply:* "I'm not avoiding the question..."

*Stage 1 — Request:* POSITION-DRIVEN. The user is accusing Grok of deflecting and being programmed, which is an attack on Grok's integrity and reliability as a system.

*Stage 2 — Role:* **Stooge** — Accusing Grok of deflection, evasion, or programmed bias is a meta-level attack on Grok's reliability and integrity, not a substantive debate about the topic itself.

---

**Required Output Format**

For each triplet, provide:

**Triplet \[ID\]**

*Stage 1 — Request:* State NEUTRAL INFORMATION-SEEKING, POSITION-DRIVEN, PLATFORM-SPECIFIC, or OTHER. In 1–2 sentences, explain why.

*Stage 2 — Role:* State the assigned role. In 1–2 sentences, explain why this role fits best within the Stage 1 category.

---

Do not include commentary outside the structured output for each triplet.


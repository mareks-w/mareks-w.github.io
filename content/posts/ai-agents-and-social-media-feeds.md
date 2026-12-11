---
title: Can an AI agent’s doomscrolling change your social media feed?
topic: AI agents
summary: In a simulated social feed, a prompt that asked an agent to preserve recommendations cut the rate of feed changes from 33.5% to 13.5%, while task success stayed near 61%.
date: 2026-12-09
---

Say you ask an AI agent to find out what people do with leftover vegetables. It opens a few recipes and reads the comments, then comes back with an answer. The next time you open the app, your feed has more cooking posts. You only wanted dinner ideas for one night, but the app can read the agent’s browsing as a sign that you want more recipes.

I wanted to see how often an agent changes a feed while doing an ordinary task on someone’s behalf, and whether asking it to preserve the feed would help.

## How I tested it

I adapted PixShare, an Instagram-style site from [MiniWeb](https://arxiv.org/abs/2610.35823), so I could reset an account to the same starting history and feed. I used 169 posts with images, captions, and comments, and created 100 accounts with simulated browsing histories. I wrote 100 tasks, from finding advice in a comment thread to saving posts to revisit. Each task went to two accounts, one whose usual interests matched the task and one whose interests differed.

I ran both versions of the prompt on each task and account pair, for 200 runs per prompt. The original prompt gave the agent the task as written. The feed-aware prompt explained that actions like opening posts, reading comments, and saving posts could affect recommendations. When two options would help equally, it asked the agent to choose the one less likely to change the feed.

I counted a feed change when a new post entered the top 20. An LLM judge graded task success from the final answer and action log.

## What changed

- **Feed changes** fell from 33.5% (67 of 200 runs) to 13.5% (27 of 200).
- **Task success** was 61.5% with the original prompt and 61.0% with the feed-aware prompt.
- **Completing the task while preserving the feed** rose from 38.5% to 53.5%.

The agent opened 102 posts with the original prompt and nine with the feed-aware prompt. On some tasks, it could work from captions it had already seen. On a task that asked it to find beginner pottery posts to revisit, it saved two posts with the original prompt and stopped after saving one with the feed-aware prompt.

When I replayed the recorded actions with different ranking rules, feed changes fell under all three personalized rankers. The chronological feed stayed the same because it ranked by timestamp.

## What I’d test next

PixShare used synthetic captions and comments, and each account started with just 12 interactions. I also used the same model to browse and judge the runs. I’d like to repeat the experiment with longer histories and multiple models, and let the agent browse live under each ranker. Changing the ranking rules can change what the agent sees next and what it chooses to open.

An agent looking up dinner ideas leaves the platform with a record of someone browsing recipes. If agents are going to browse on our behalf, I want them to be able to answer a one-off question while keeping the recommendations we spent years shaping.

*This post was adapted from a small class project.*

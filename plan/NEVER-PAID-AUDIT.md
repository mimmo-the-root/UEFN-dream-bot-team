# NEVER-PAID-AUDIT (T-238 / pkg-431)

Owner rule: free mode ALWAYS and ONLY free models, never the paid one. Test: tests/test_never_paid_guarantee.py.

| # | Hole found | Where | Fix |
|---|------------|-------|-----|
| 1 | In mode free (or when the budget governor says free) the router still walked the whole chain, which ends with DeepSeek and ZenMux (paid: true): when every free provider failed it called a paid one. | user-level-hooks/dream_router.py route() | route() drops providers marked paid (and claude-plan / anthropic) from the chain when mode is free/safe or the governor says free; a paid pin `dream:<paid>/<model>` is refused with a logged reason; a package pin on a paid provider is ignored. |
| 2 | The model keeper treated any `:free` model name as free before checking the provider, so a paid provider with a `:free` name passed; DeepSeek and ZenMux were not in its paid set. | tools/model_keeper.py is_free() | Paid provider check first; PAID_PROVIDERS now includes deepseek and zenmux. |

Checked and sound: budget_governor (mode is monotonic in weekly_used_pct 0..100; limit hit = free), model_health (402 is permanent, never due).
Definition used for "free allowlist" in the router: provider not marked paid and not claude-plan/anthropic; in the keeper: :free suffix, keyless provider, or catalog free/price 0, never a model marked paid by a 402.

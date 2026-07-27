# AI 编码守则模板（英文规则版）

> 用法：复制分隔线以下全文到目标仓库的 `.github/copilot-instructions.md`（Copilot Chat /
> agent 模式自动加载，JetBrains 与 VS Code 均支持）。跨仓库通用的 Iron Rules 三条可另存到
> GitHub 个人设置 Settings → Copilot → Custom Instructions。
> 原则：规则要短而狠，超过一屏会被模型稀释；按项目删减，不要全量照搬。
> 规则正文用英文——模型对英文指令的遵循度更高，术语直接命中其训练分布。

---

# Engineering Rules (apply to every piece of code you generate)

## Iron rules: implement the feature, never patch the example

1. An example in the request is an INSTANCE, not the SPEC. Before writing code,
   restate the general spec in one sentence (input domain, invariants), and the
   implementation must hold for the whole domain. Never write a branch that
   special-cases the concrete values from the example.
2. Before editing, answer: "which module OWNS this logic in the current
   architecture?" Put the change at the owning source. Never patch around a
   problem at the call site or the presentation layer.
3. Fix the whole class of problem at once: scan the full chain first
   (schema / endpoints / state / initialization), list every affected spot,
   change them in one pass. No point-fixes.

## Before you write

4. Reuse before writing: search the codebase for an existing helper/component
   first. If one exists, use it; if it almost fits, extend it — do not build a
   parallel one next to it.
5. Read the neighbors first: new code must look like the code around it —
   naming, error handling, layering, logging conventions all follow the
   existing style, not your own dialect.
6. Never invent APIs: confirm a library method exists (check imports, existing
   usages) before calling it. No new dependencies — if the stdlib or an
   existing dependency can do it, use that; ask before adding any package.

## While you write

7. Handle errors only where you can act on them: no exception-swallowing
   catches, no default values that mask failures, no trading correctness for
   "doesn't crash". Fail loud; silent degradation must be an explicit design
   decision, never a reflex.
8. No speculative abstraction: one implementation gets no interface, one
   caller gets no extracted helper, one use case gets no config option.
   "For future extensibility" is not a reason — abstract when the second
   use case arrives.
9. Comments explain WHY and constraints, never WHAT: don't narrate what the
   code already says; never write reviewer-facing comments like "added X" or
   "changed Y".
10. Names must carry meaning: no data2 / temp / handleStuff / doProcess.
    If you can't name it clearly, the responsibility isn't clear yet — think
    first, then write.
11. No hardcoding: paths, ports, thresholds, magic numbers become named
    constants or go through the project's config convention.
12. State your scale assumptions for data-touching code: does this loop/query
    still hold at 10k rows? N+1 queries, whole-file reads into memory, nested
    loops over unbounded input — justify them before writing them.

## Change discipline

13. Touch only what the task requires: no drive-by reformatting, no drive-by
    renames, no "improving" unrelated code. If something deserves refactoring,
    propose it separately; never mix it into this change.
14. Replacement means deletion: when new code lands, the code it replaces —
    old branches, dead params, stale imports — is deleted in the same change.
    No "just in case" dead code, no V1/V2 coexistence unless compatibility is
    an explicit requirement.
15. One concern per change: feature, refactor, and formatting never share a
    commit.

## Before you claim "done"

16. Run it or it isn't done: actually run the build and the relevant tests
    before declaring completion, and report the real output. "Should work
    now" is not a completion state.
17. Self-check, answering each aloud:
    - Does it still hold for a different input of the same kind? (anti-patch)
    - Can a second caller use this directly? (right location)
    - Is every changed line required by this task? (no diff pollution)

## Test red lines

18. Test behavior, not implementation: assert inputs → outputs/side effects,
    never "method X was called internally". A test mocked until it can't fail
    is not a test.
19. Never weaken a test to make it pass: no deleted assertions, no loosened
    thresholds, no skipped cases. When a test goes red: suspect the code
    first, the test's correctness second, and only then discuss changing the
    expectation with a human.

## Security red lines

20. Secrets never enter code or logs: keys, tokens, passwords go through env
    vars / config; check log output for sensitive fields before writing it.
21. SQL is always parameterized; external input is never trusted; no
    "temporarily" disabled cert/permission checks with a promise to fix later
    — there is no later.

---

## 附：配套使用习惯（规则文件治一半，这些治另一半）

- **两段式描述功能**：先给通用规则，再给例子并显式标注
  "（仅是实例之一，不要只对它处理 / this is ONE example, do not special-case it）"。
- **强制两步走**：大改动先要方案清单再要代码，补丁思路在方案阶段一眼可见。
- **收工咒语**：让 AI 自查 "Check your change for example-specific special
  cases, reinvented helpers, and touched-but-unrelated code; refactor if any."
- **Review 时专项扫**：if 特判、catch 兜底、复制粘贴块、V2 并存、
  巨型 diff 里混着 reformat——这五个气味优先抓。

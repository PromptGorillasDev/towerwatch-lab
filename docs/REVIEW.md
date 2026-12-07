# Review checklist

Every merge request is reviewed against these rules before it goes into main.

1. **No secrets in code.** Tokens, passwords and keys come from the environment, never from
   a string in the source.
2. **No silent failures.** Don't catch an exception just to ignore it. Log it, raise it, or
   return a result that says it failed.
3. **Every new public function has a test.** Public means: no leading underscore.
4. **No leftover debug output.** No `print` calls that were only there while debugging.
5. **Times are timezone-aware UTC.** No `datetime.now()` or `datetime.utcnow()` without a
   timezone.

A finding names the file, the line, the rule it breaks, and why it matters.

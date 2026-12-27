# ADR 2: Numbers come from XBRL
Status: accepted

Decision: answer number questions from SEC XBRL company facts using a rule router.

Why: exact values with a traceable tag and filing number. A model reading tables can
pick the wrong row, unit or year.

Consequences: dev numeric accuracy 15/15. Only mapped metrics work, and the question
must name the company. The first filed value is used, not later restatements.

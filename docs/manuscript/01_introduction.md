# Introduction

A question-oriented knowledge system has two responsibilities: keep
track of the question as a durable object, and make the route from a
question to results explainable. ATLAS provides a Python package for
these tasks. It represents knowledge items as entities, captures
structural regularities as patterns, and represents the question as an
explicit query with context and priority [@architecture; @api]. This
separation lets a maintainer inspect the inquiry's state independently
of the heuristics used to find candidate sources.

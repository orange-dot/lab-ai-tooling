---
title: "Front Matter"
slug: "front-matter"
kind: "front-matter"
section_code: "Front"
source_html: "${HOME}/Downloads/C++ Core Guidelines.html"
source_anchor: "c-core-guidelines"
build_script: "${LAB_ROOT}/plugins/cpp-core-guidelines/scripts/build_library.py"
---

# Front Matter

Source anchor: `c-core-guidelines`

Summary: This is a living document under continuous improvement. Had it been an open-source (code) project, this would have been release 0.8. Copying, use, modification, and creation of...

Captured rule-like headings: 0

## Extract

Jul 8, 2025

Editors:

- [Bjarne Stroustrup](https://www.stroustrup.com/)
- [Herb Sutter](https://herbsutter.com/)

This is a living document under continuous improvement. Had it been an open-source (code) project, this would have been release 0.8. Copying, use, modification, and creation of derivative works from this project is licensed under an MIT-style license. Contributing to this project requires agreeing to a Contributor License. See the accompanying [LICENSE](https://github.com/isocpp/CppCoreGuidelines/blob/master/LICENSE) file for details. We make this project available to “friendly users” to use, copy, modify, and derive from, hoping for constructive input.

Comments and suggestions for improvements are most welcome. We plan to modify and extend this document as our understanding improves and the language and the set of available libraries improve. When commenting, please note [the introduction](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-introduction) that outlines our aims and general approach. The list of contributors is [here](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#ss-ack).

Problems:

- The sets of rules have not been completely checked for completeness, consistency, or enforceability.
- Triple question marks (???) mark known missing information.
- Update reference sections; many pre-C++11 sources are too old.
- For a more-or-less up-to-date to-do list see: [To-do: Unclassified proto-rules](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-unclassified) .

You can [read an explanation of the scope and structure of this Guide](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-abstract) or just jump straight in:

- [In: Introduction](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-introduction)
- [P: Philosophy](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-philosophy)
- [I: Interfaces](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-interfaces)
- [F: Functions](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-functions)
- [C: Classes and class hierarchies](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-class)
- [Enum: Enumerations](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-enum)
- [R: Resource management](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-resource)
- [ES: Expressions and statements](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-expr)
- [Per: Performance](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-performance)
- [CP: Concurrency and parallelism](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-concurrency)
- [E: Error handling](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-errors)
- [Con: Constants and immutability](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-const)
- [T: Templates and generic programming](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-templates)
- [CPL: C-style programming](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-cpl)
- [SF: Source files](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-source)
- [SL: The Standard Library](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#sl-the-standard-library)

Supporting sections:

- [A: Architectural ideas](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-a)
- [NR: Non-Rules and myths](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-not)
- [RF: References](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-references)
- [Pro: Profiles](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-profile)
- [GSL: Guidelines support library](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-gsl)
- [NL: Naming and layout suggestions](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-naming)
- [FAQ: Answers to frequently asked questions](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-faq)
- [Appendix A: Libraries](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-libraries)
- [Appendix B: Modernizing code](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-modernizing)
- [Appendix C: Discussion](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-discussion)
- [Appendix D: Supporting tools](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-tools)
- [Glossary](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-glossary)
- [To-do: Unclassified proto-rules](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-unclassified)

You can sample rules for specific language features:

- assignment: [regular types](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-regular) – [prefer initialization](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-initialize) – [copy](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-copy-semantic) – [move](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-move-semantic) – [other operations](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-matched) – [default](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-eqdefault)
- `class` : [data](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-org) – [invariant](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-struct) – [members](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-member) – [helpers](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-helper) – [concrete types](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#ss-concrete) – [ctors, =, and dtors](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-ctor) – [hierarchy](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#ss-hier) – [operators](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#ss-overload)
- `concept` : [rules](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#ss-concepts) – [in generic programming](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rt-raise) – [template arguments](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rt-concepts) – [semantics](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rt-low)
- constructor: [invariant](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-struct) – [establish invariant](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-ctor) – [`throw`](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-throw) – [default](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-default0) – [not needed](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-default) – [`explicit`](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-explicit) – [delegating](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-delegating) – [`virtual`](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-ctor-virtual)
- derived `class` : [when to use](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rh-domain) – [as interface](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rh-abstract) – [destructors](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rh-dtor) – [copy](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rh-copy) – [getters and setters](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rh-get) – [multiple inheritance](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rh-mi-interface) – [overloading](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rh-using) – [slicing](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-copy-virtual) – [`dynamic_cast`](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rh-dynamic_cast)
- destructor: [and constructors](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-matched) – [when needed?](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-dtor) – [must not fail](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-dtor-fail)
- exception: [errors](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#s-errors) – [`throw`](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#re-throw) – [for errors only](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#re-errors) – [`noexcept`](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#re-noexcept) – [minimize `try`](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#re-catch) – [what if no exceptions?](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#re-no-throw-codes)
- `for` : [range-for and for](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#res-for-range) – [for and while](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#res-for-while) – [for-initializer](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#res-for-init) – [empty body](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#res-empty) – [loop variable](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#res-loop-counter) – [loop variable type ???](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#res-???)
- function: [naming](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rf-package) – [single operation](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rf-logical) – [no throw](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rf-noexcept) – [arguments](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rf-smart) – [argument passing](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rf-conventional) – [multiple return values](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rf-out-multi) – [pointers](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rf-return-ptr) – [lambdas](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rf-capture-vs-overload)
- `inline` : [small functions](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rf-inline) – [in headers](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rs-inline)
- initialization: [always](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#res-always) – [prefer `{}`](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#res-list) – [lambdas](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#res-lambda-init) – [default member initializers](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-in-class-initializer) – [class members](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-initialize) – [factory functions](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-factory)
- lambda expression: [when to use](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#ss-lambdas)
- operator: [conventional](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#ro-conventional) – [avoid conversion operators](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#ro-conversion) – [and lambdas](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#ro-lambda)
- `public` , `private` , and `protected` : [information hiding](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-private) – [consistency](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rh-public) – [`protected`](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rh-protected)
- `static_assert` : [compile-time checking](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rp-compile-time) – [and concepts](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rt-check-class)
- `struct` : [for organizing data](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-org) – [use if no invariant](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-struct) – [no private members](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-class)
- `template` : [abstraction](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rt-raise) – [containers](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rt-cont) – [concepts](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rt-concepts)
- `unsigned` : [and signed](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#res-mix) – [bit manipulation](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#res-unsigned)
- `virtual` : [interfaces](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#ri-abstract) – [not `virtual`](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-concrete) – [destructor](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-dtor-virtual) – [never fail](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#rc-dtor-fail)

You can look at design concepts used to express the rules:

- assertion: ???
- error: ???
- exception: exception guarantee (???)
- failure: ???
- invariant: ???
- leak: ???
- library: ???
- precondition: ???
- postcondition: ???
- resource: ???

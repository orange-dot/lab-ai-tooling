---
title: "RF: References"
slug: "rf-references"
kind: "support"
section_code: "RF"
source_html: "${HOME}/Downloads/C++ Core Guidelines.html"
source_anchor: "rf-references"
build_script: "${LAB_ROOT}/plugins/cpp-core-guidelines/scripts/build_library.py"
---

# RF: References

Source anchor: `rf-references`

Summary: Many coding standards, rules, and guidelines have been written for C++, and especially for specialized uses of C++. Many

Captured rule-like headings: 6

## Extract

Many coding standards, rules, and guidelines have been written for C++, and especially for specialized uses of C++. Many

- focus on lower-level issues, such as the spelling of identifiers
- are written by C++ novices
- see “stopping programmers from doing unusual things” as their primary aim
- aim at portability across many compilers (some 10 years old)
- are written to preserve decades old code bases
- aim at a single application domain
- are downright counterproductive
- are ignored (must be ignored by programmers to get their work done well)

A bad coding standard is worse than no coding standard. However an appropriate set of guidelines are much better than no standards: “Form is liberating.”

Why can’t we just have a language that allows all we want and disallows all we don’t want (“a perfect language”)? Fundamentally, because affordable languages (and their tool chains) also serve people with needs that differ from yours and serve more needs than you have today. Also, your needs change over time and a general-purpose language is needed to allow you to adapt. A language that is ideal for today would be overly restrictive tomorrow.

Coding guidelines adapt the use of a language to specific needs. Thus, there cannot be a single coding style for everybody. We expect different organizations to provide additions, typically with more restrictions and firmer style rules.

Reference sections:

- [RF.rules: Coding rules](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#ss-rules)
- [RF.books: Books with coding guidelines](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#ss-books)
- [RF.C++: C++ Programming (C++11/C++14/C++17)](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#ss-cplusplus)
- [RF.web: Websites](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#ss-web)
- [RS.video: Videos about “modern C++”](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#ss-vid)
- [RF.man: Manuals](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#ss-man)
- [RF.core: Core Guidelines materials](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#ss-core)

## RF.rules: Coding rules

- [AUTOSAR Guidelines for the use of the C++14 language in critical and safety-related systems v22.11](https://www.autosar.org/fileadmin/standards/R22-11/AP/AUTOSAR_RS_CPP14Guidelines.pdf) (obsolete, replaced by [MISRA C++:2023](https://misra.org.uk/product/misra-cpp2023/) )
- [Boost Library Requirements and Guidelines](https://www.boost.org/development/requirements.html) . ???.
- [Bloomberg: BDE C++ Coding](https://github.com/bloomberg/bde/wiki/CodingStandards.pdf) . Has a strong emphasis on code organization and layout.
- Facebook: ???
- [GCC Coding Conventions](https://gcc.gnu.org/codingconventions.html) . C++03 and (reasonably) a bit backwards looking.
- [Google C++ Style Guide](https://google.github.io/styleguide/cppguide.html) . Geared toward C++17 and (also) older code bases. Google experts are now actively collaborating here on helping to improve these Guidelines, and hopefully to merge efforts so these can be a modern common set they could also recommend.
- [JSF++: JOINT STRIKE FIGHTER AIR VEHICLE C++ CODING STANDARDS](https://www.stroustrup.com/JSF-AV-rules.pdf) . Document Number 2RDU00001 Rev C. December 2005. For flight control software. For hard-real-time. This means that it is necessarily very restrictive (“if the program fails somebody dies”). For example, no free store allocation or deallocation is allowed to occur after the plane takes off (no memory overflow and no fragmentation allowed). No exception is allowed to be used (because there was no available tool for guaranteeing that an exception would be handled within a fixed short time). Libraries used have to have been approved for mission critical applications. Any similarities to this set of guidelines are unsurprising because Bjarne Stroustrup was an author of JSF++. Recommended, but note its very specific focus.
- [MISRA C++:2023 Guidelines for the use C++17 in critical systems](https://misra.org.uk/product/misra-cpp2023/) .
- [Using C++ in Mozilla Code](https://firefox-source-docs.mozilla.org/code-quality/coding-style/using_cxx_in_firefox_code.html) . As the name indicates, this aims for portability across many (old) compilers. As such, it is restrictive.
- [Geosoft.no: C++ Programming Style Guidelines](https://geosoft.no/development/cppstyle.html) . ???.
- [Possibility.com: C++ Coding Standard](https://www.possibility.com/Cpp/CppCodingStandard.html) . ???.
- [SEI CERT: Secure C++ Coding Standard](https://wiki.sei.cmu.edu/confluence/x/Wnw-BQ) . A very nicely done set of rules (with examples and rationales) done for security-sensitive code. Many of their rules apply generally.
- [High Integrity C++ Coding Standard](https://www.codingstandard.com/) .
- [llvm](https://llvm.org/docs/CodingStandards.html) . Somewhat brief, based on C++14, and (not unreasonably) adjusted to its domain.
- ???

## RF.books: Books with coding guidelines

- [Meyers96](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#Meyers96) Scott Meyers: *More Effective C++* . Addison-Wesley 1996.
- [Meyers97](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#Meyers97) Scott Meyers: *Effective C++, Second Edition* . Addison-Wesley 1997.
- [Meyers01](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#Meyers01) Scott Meyers: *Effective STL* . Addison-Wesley 2001.
- [Meyers05](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#Meyers05) Scott Meyers: *Effective C++, Third Edition* . Addison-Wesley 2005.
- [Meyers15](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#Meyers15) Scott Meyers: *Effective Modern C++* . O’Reilly 2015.
- [SuttAlex05](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#SuttAlex05) Sutter and Alexandrescu: *C++ Coding Standards* . Addison-Wesley 2005. More a set of meta-rules than a set of rules. Pre-C++11.
- [Stroustrup05](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#Stroustrup05) Bjarne Stroustrup: [A rationale for semantically enhanced library languages](https://www.stroustrup.com/SELLrationale.pdf) . LCSD05. October 2005.
- [Stroustrup14](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#Stroustrup05) Stroustrup: [A Tour of C++](https://www.stroustrup.com/Tour.html) . Addison-Wesley 2014. Each chapter ends with an advice section consisting of a set of recommendations.
- [Stroustrup13](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#Stroustrup13) Stroustrup: [The C++ Programming Language (4th Edition)](https://www.stroustrup.com/4th.html) . Addison-Wesley 2013. Each chapter ends with an advice section consisting of a set of recommendations.
- Stroustrup: [Style Guide](https://www.stroustrup.com/Programming/PPP-style.pdf) for [Programming: Principles and Practice using C++](https://www.stroustrup.com/programming.html) . Mostly low-level naming and layout rules. Primarily a teaching tool.

## RF.C++: C++ Programming (C++11/C++14)

- [TC++PL4](https://www.stroustrup.com/4th.html) : A thorough description of the C++ language and standard libraries for experienced programmers.
- [Tour++](https://www.stroustrup.com/Tour.html) : An overview of the C++ language and standard libraries for experienced programmers.
- [Programming: Principles and Practice using C++](https://www.stroustrup.com/programming.html) : A textbook for beginners and relative novices.

## RF.web: Websites

- [isocpp.org](https://isocpp.org/)
- [Bjarne Stroustrup’s home pages](https://www.stroustrup.com/)
- [WG21](https://www.open-std.org/jtc1/sc22/wg21/)
- [Boost](https://www.boost.org/)
- [Adobe open source](https://opensource.adobe.com/)
- [Poco libraries](https://pocoproject.org/)
- Sutter’s Mill?
- ???

## RS.video: Videos about “modern C++”

- Bjarne Stroustrup: [C++11 Style](https://learn.microsoft.com/en-us/shows/goingnative-2012/keynote-bjarne-stroustrup-cpp11-style) . 2012.
- Bjarne Stroustrup: [The Essence of C++: With Examples in C++84, C++98, C++11, and C++14](https://learn.microsoft.com/en-us/shows/goingnative-2013/opening-keynote-bjarne-stroustrup) . 2013
- All the talks from [CppCon ’14](https://isocpp.org/blog/2014/11/cppcon-videos-c9)
- Bjarne Stroustrup: [The essence of C++](https://www.youtube.com/watch?v=86xWVb4XIyE) at the University of Edinburgh. 2014.
- Bjarne Stroustrup: [The Evolution of C++ Past, Present and Future](https://www.youtube.com/watch?v=_wzc7a3McOs) . CppCon 2016 keynote.
- Bjarne Stroustrup: [Make Simple Tasks Simple!](https://www.youtube.com/watch?v=nesCaocNjtQ) . CppCon 2014 keynote.
- Bjarne Stroustrup: [Writing Good C++14](https://www.youtube.com/watch?v=1OEu9C51K2A) . CppCon 2015 keynote about the Core Guidelines.
- Herb Sutter: [Writing Good C++14… By Default](https://www.youtube.com/watch?v=hEx5DNLWGgA) . CppCon 2015 keynote about the Core Guidelines.
- CppCon 15
- ??? C++ Next
- ??? Meting C++
- ??? more ???

## RF.man: Manuals

- ISO C++ Standard C++11.
- ISO C++ Standard C++14.
- [ISO C++ Standard C++17](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2016/n4606.pdf) . Committee Draft.
- [Palo Alto “Concepts” TR](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2012/n3351.pdf) .
- [ISO C++ Concepts TS](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2015/n4553.pdf) .
- [WG21 Ranges report](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2016/n4569.pdf) . Draft.

## RF.core: Core Guidelines materials

This section contains materials that have been useful for presenting the core guidelines and the ideas behind them:

- [Our documents directory](https://github.com/isocpp/CppCoreGuidelines/tree/master/docs)
- Stroustrup, Sutter, and Dos Reis: [A brief introduction to C++’s model for type- and resource-safety](https://www.stroustrup.com/resource-model.pdf) . A paper with lots of examples.
- Sergey Zubkov: [a Core Guidelines talk](https://www.youtube.com/watch?v=DyLwdl_6vmU) and here are the [slides](https://www.slideshare.net/slideshow/c-core-guidelines-72335317/72335317) . In Russian. 2017.
- Neil MacIntosh: [The Guideline Support Library: One Year Later](https://www.youtube.com/watch?v=_GhNnCuaEjo) . CppCon 2016.
- Bjarne Stroustrup: [Writing Good C++14](https://www.youtube.com/watch?v=1OEu9C51K2A) . CppCon 2015 keynote.
- Herb Sutter: [Writing Good C++14… By Default](https://www.youtube.com/watch?v=hEx5DNLWGgA) . CppCon 2015 keynote.
- Peter Sommerlad: [C++ Core Guidelines - Modernize your C++ Code Base](https://www.youtube.com/watch?v=fQ926v4ZzAM) . ACCU 2017.
- Bjarne Stroustrup: [No Littering!](https://www.youtube.com/watch?v=01zI9kV4h8c) . Bay Area ACCU 2016. It gives some idea of the ambition level for the Core Guidelines.

Note that slides for CppCon presentations are available (links with the posted videos).

Contributions to this list would be most welcome.

## Acknowledgements

Thanks to the many people who contributed rules, suggestions, supporting information, references, etc.:

- Peter Juhl
- Neil MacIntosh
- Axel Naumann
- Andrew Pardoe
- Gabriel Dos Reis
- Zhuang, Jiangang (Jeff)
- Sergey Zubkov

and see the contributor list on the github.

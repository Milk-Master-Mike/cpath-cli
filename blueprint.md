CPath — Full Project Blueprint

1. Project Definition

Project Name

CPath

Purpose

CPath is a Linux command-line navigation utility that allows users to locate and interact with directories by name without needing to know or repeatedly type their full filesystem paths.

Example:

cpath hivecode

Instead of:

cd /home/user/projects/development/HiveCode

CPath acts as a path-resolution layer between the user and tools already installed on the operating system.

It should not attempt to replace standard Linux utilities. It should locate the requested directory and intelligently pass that resolved path to the requested system command.

---

2. Core Product Principles

2.1 Name Over Path

The user should generally need to remember only the directory name.

cpath hivecode

rather than its absolute location.

2.2 Case-Insensitive Discovery

Directory lookup should ignore capitalization.

The following should resolve identically when appropriate:

cpath hivecode
cpath HiveCode
cpath HIVECODE

2.3 Safe Default Behavior

Plain:

cpath <directory>

means:

«Find the directory and change into it.»

If exactly one directory is found, CPath should enter it.

If multiple directories are found, CPath should not guess.

It should present usable choices.

Example:

Multiple matches found:

cd /home/user/projects/HiveCode
cd /home/user/archive/HiveCode
cd /home/user/testing/HiveCode

2.4 Reuse Existing Tools

CPath should detect tools already available on the operating system.

Examples:

ls
tree
du
git
code
nano
vim
xdg-open

CPath uses those tools rather than recreating them.

2.5 Lightweight Shell Integration

Because a standalone child process cannot change the working directory of its parent shell, CPath should use a minimal shell integration layer for operations such as "cd".

The majority of CPath functionality should remain separate from shell-specific code.

---

3. Target Platforms

Initial supported environment:

Linux
Ubuntu
Bash

Future shell support may include:

Zsh
Fish

Future platform support may include other Linux distributions where practical.

Windows and macOS are outside the initial product scope unless added in a later milestone.

---

4. User Interface

Primary Command

cpath

Basic Navigation

cpath hivecode

Resolve and enter the directory.

Path Resolution

cpath -pwd hivecode

Print the resolved absolute path.

Directory Listing

cpath -ls hivecode

Run the installed "ls" command against the directory.

Tree View

cpath -tree hivecode

Run the installed "tree" command against the resolved directory.

Disk Usage

cpath -du hivecode

Run the available disk-usage utility.

Open Directory

cpath -open hivecode

Open the directory using the appropriate installed desktop utility.

Editor / Development Tool Integration

Examples:

cpath -code hivecode
cpath -nano hivecode
cpath -vim hivecode

Available actions depend on tools detected on the machine.

Capability Refresh

cpath -update

Refresh CPath's knowledge of:

- indexed directories
- installed commands
- available integrations
- environment capability information

Help

cpath -help

Display CPath usage and commands available on the current system.

Version

cpath -version

Display installed CPath version.

---

5. Directory Resolution Behavior

CPath must support four resolution states.

Exact Single Match

One directory is found.

CPath performs the requested action automatically.

Exact Multiple Matches

Multiple directories share the requested name.

CPath presents the matches instead of selecting one silently.

No Match

CPath reports that no matching directory could be found.

Approximate Match

Later versions may support fuzzy matching.

Example:

cpath hive

could suggest:

HiveCode
HiveServer
HiveDocs

Approximate matching must never silently navigate to an uncertain result.

---

6. Search Architecture

CPath should not repeatedly perform an expensive full filesystem crawl for every command.

The project should support two resolution methods.

Direct Search

Useful during initial installation, debugging, or when no index exists.

Indexed Search

CPath maintains a lightweight directory index for fast lookup.

Default indexing scope should begin with:

$HOME

Additional roots may later be configurable.

The system should avoid indexing restricted, virtual, temporary, or irrelevant filesystem locations unless explicitly configured.

---

7. CPath Index

The index should contain enough information to resolve directories efficiently.

Potential stored information:

directory name
absolute path
parent path
last indexed timestamp
last accessed timestamp
usage count

The implementation should remain lightweight.

A database server is unnecessary.

Acceptable storage approaches include:

JSON
SQLite
flat indexed data

The implementation can determine the most appropriate solution.

---

8. Capability Detection

CPath should inspect the current system and determine which compatible commands are available.

Example capability state:

ls        available
tree      available
du        available
code      available
git       available
nano      available
vim       unavailable
xdg-open  available

The detected capabilities determine which CPath actions can be offered.

CPath should not fail because an optional command is missing.

Instead:

cpath -tree hivecode

could return:

tree is not installed on this system.

CPath should not install software without explicit user action.

---

9. Command Adapter System

External command support should be modular.

Conceptually:

CPath
 ├── resolver
 ├── index
 ├── shell bridge
 └── command adapters
      ├── ls
      ├── tree
      ├── du
      ├── code
      ├── git
      └── open

An adapter defines how a resolved directory is passed to an installed tool.

This avoids hardcoding all command behavior into the core resolver.

---

10. Argument Passthrough

CPath should eventually allow command-specific arguments to pass through safely.

Example:

cpath -ls hivecode -- -lah

Conceptually executes:

ls -lah /resolved/path/HiveCode

Another example:

cpath -tree hivecode -- -L 2

Conceptually executes:

tree -L 2 /resolved/path/HiveCode

The separator:

--

should clearly distinguish CPath arguments from downstream command arguments.

---

11. Multiple Result Handling

Initial behavior:

Multiple matches found:
cd /path/one/HiveCode
cd /path/two/HiveCode

Future behavior may include interactive numbered selection:

1. ~/projects/HiveCode
2. ~/archive/HiveCode
3. ~/testing/HiveCode

Select: 1

Optional fuzzy selector integrations may later be supported if tools such as "fzf" are installed.

CPath must still function without them.

---

12. Ranking and Learning

Later versions may rank ambiguous matches using local usage history.

Possible ranking factors:

most recently used
most frequently used
shortest path
configured favorite
current project proximity

Example:

cpath hivecode

If multiple matches exist, frequently used paths could appear first.

CPath should still expose all valid matches.

---

13. Bookmarks

CPath may support explicit user shortcuts.

Example:

cpath -mark hc hivecode

Then:

cpath hc

resolves the bookmarked location.

Potential management commands:

cpath -marks
cpath -unmark hc

Bookmarks should override fuzzy resolution but should not unexpectedly replace exact directory-name behavior without a documented precedence rule.

---

14. Configuration

User configuration should live under an appropriate XDG-compatible location such as:

~/.config/cpath/

Potential configuration includes:

search roots
ignored paths
ranking preferences
enabled integrations
index behavior
history behavior
shell integration settings

Configuration should remain optional.

CPath should work with sensible defaults after installation.

---

15. Cache and Runtime Data

Runtime data should be separated from user configuration.

Possible locations:

~/.cache/cpath/

or another appropriate XDG path.

Potential runtime data:

directory index
capability cache
usage history
temporary state

---

16. Update Model

CPath Capability Update

cpath -update

Refreshes local operational data.

This may include:

filesystem directory index
installed command detection
available command adapters
shell/environment state

CPath Software Upgrade

Updating the CPath application itself should remain conceptually separate.

Potential command:

cpath -upgrade

This avoids overloading "-update" with two unrelated responsibilities.

---

17. Installation

CPath should provide a simple installation process.

Installation responsibilities:

install CPath executable/core
create configuration directories if required
create cache directories if required
install shell bridge
preserve existing shell configuration
initialize directory index
detect system capabilities

For Bash on Ubuntu, integration may use:

~/.bash_aliases

when appropriate.

Installation must not overwrite the user's file.

Only the required CPath integration should be added.

---

18. Uninstallation

CPath should provide a clean removal path.

Uninstallation should be capable of removing:

CPath binaries
CPath shell hook
CPath cache
optional CPath configuration

User-created configuration should not be destroyed silently.

---

19. Diagnostics

CPath should provide a diagnostic command.

Potential syntax:

cpath -doctor

It should inspect:

shell integration
index availability
configuration validity
cache access
command detection
filesystem permissions
CPath executable
version information

This creates a simple troubleshooting path for users.

---

20. Error Handling

CPath should return clear human-readable errors.

Examples:

No directory found matching "hivecode".

Multiple directories match "hivecode".

tree is not installed.

CPath index is unavailable. Run: cpath -update

Permission denied while searching: /path

Errors should avoid dumping stack traces during normal use.

Developer/debug modes may expose additional information.

---

21. Safety Requirements

CPath must safely handle directory names containing:

spaces
quotes
parentheses
unicode characters
shell-sensitive characters

Paths must be quoted or escaped correctly.

External command invocation must avoid unsafe shell interpolation.

Search results must never be evaluated as arbitrary executable shell text.

---

22. Performance Goals

Normal indexed lookup should feel effectively immediate.

Target behavior:

cpath hivecode

should normally resolve without a noticeable filesystem crawl.

"cpath -update" may perform the heavier filesystem indexing operation.

Incremental indexing may be introduced later to reduce refresh cost.

---

23. Testing Scope

CPath should include automated tests covering:

single directory resolution
case-insensitive lookup
no-result lookup
multiple-result lookup
spaces in directory names
special characters
index generation
index refresh
command detection
adapter execution
argument passthrough
configuration loading
shell integration output
error conditions

Integration tests should verify actual shell behavior where practical.

---

24. Documentation Scope

The repository should include:

README
installation instructions
quick-start examples
command reference
configuration reference
architecture overview
contribution guidance
uninstall instructions
troubleshooting section

The README should demonstrate the core value immediately:

cpath hivecode

instead of:

cd /home/user/projects/development/HiveCode

---

25. Repository Structure

A possible conceptual structure:

cpath/
├── src/
│   ├── resolver/
│   ├── index/
│   ├── commands/
│   ├── config/
│   ├── history/
│   └── cli/
├── shell/
│   ├── bash/
│   ├── zsh/
│   └── fish/
├── tests/
├── scripts/
├── docs/
├── README.md
├── LICENSE
└── CHANGELOG.md

Exact implementation structure should be determined during development rather than treated as mandatory architecture.

---

26. Full Build Roadmap

Milestone 1 — Functional CPath Core

Goal

Produce the first usable CPath release capable of reliably finding directories and navigating to them.

Phase 1 — CLI Foundation

Node 1

Create the "cpath" command entry point.

Node 2

Parse a directory-name argument.

Node 3

Return standard success and error states.

Node 4

Add "-help".

Node 5

Add "-version".

Phase 2 — Directory Resolver

Node 1

Search "$HOME" for exact directory-name matches.

Node 2

Make matching case-insensitive.

Node 3

Handle zero matches.

Node 4

Handle one match.

Node 5

Handle multiple matches.

Node 6

Safely handle paths containing spaces and special characters.

Phase 3 — Shell Navigation

Node 1

Create Bash shell bridge.

Node 2

Return resolved path from CPath core.

Node 3

Allow shell bridge to perform "cd".

Node 4

Verify current-shell directory changes correctly.

Node 5

Support "~/.bash_aliases" integration.

Phase 4 — Initial Installation

Node 1

Create installer.

Node 2

Install executable/core.

Node 3

Install Bash integration without overwriting existing content.

Node 4

Create CPath config/runtime directories.

Node 5

Create uninstall path.

Milestone 1 Completion Criteria

The following must work:

cpath hivecode

with correct handling of zero, one, and multiple matches.

---

Milestone 2 — Indexed Resolution

Goal

Replace repeated filesystem traversal with a fast reusable directory index.

Phase 1 — Index Storage

Node 1

Define index record format.

Node 2

Create index storage.

Node 3

Store directory names.

Node 4

Store absolute paths.

Node 5

Store indexing timestamps.

Phase 2 — Index Builder

Node 1

Scan configured search roots.

Node 2

Ignore inaccessible directories safely.

Node 3

Exclude configured ignored paths.

Node 4

Write discovered directories to index.

Node 5

Replace stale index safely.

Phase 3 — Indexed Lookup

Node 1

Query directories by name.

Node 2

Make indexed lookup case-insensitive.

Node 3

Return single results.

Node 4

Return multiple results.

Node 5

Fall back appropriately when index is unavailable.

Phase 4 — Update Command

Node 1

Implement:

cpath -update

Node 2

Refresh directory index.

Node 3

Report refresh success.

Node 4

Report indexing errors without losing the previous valid index.

Milestone 2 Completion Criteria

Normal directory resolution uses the index and no longer requires a live recursive search for every invocation.

---

Milestone 3 — Existing Tool Integration

Goal

Allow CPath to resolve a directory and invoke installed Linux utilities against it.

Phase 1 — Capability Detection

Node 1

Detect commands available through "$PATH".

Node 2

Create capability registry.

Node 3

Persist detected capabilities.

Node 4

Refresh capability data through "cpath -update".

Phase 2 — Initial Command Adapters

Node 1

Implement "-pwd".

Node 2

Implement "-ls".

Node 3

Implement "-tree".

Node 4

Implement "-du".

Node 5

Implement "-open".

Node 6

Implement "-code".

Phase 3 — Missing Tool Handling

Node 1

Detect unavailable adapters.

Node 2

Return readable missing-command messages.

Node 3

Prevent missing optional tools from affecting normal CPath operation.

Phase 4 — Dynamic Help

Node 1

Read capability registry.

Node 2

Show installed integrations in "-help".

Node 3

Differentiate available and unavailable optional actions.

Milestone 3 Completion Criteria

CPath can resolve paths and pass them safely to supported utilities already installed on the user's system.

---

Milestone 4 — Command Passthrough

Goal

Allow users to use native tool options without CPath needing to reproduce them.

Phase 1 — Argument Separation

Node 1

Support the "--" separator.

Node 2

Separate CPath arguments from downstream arguments.

Node 3

Preserve argument ordering.

Phase 2 — Safe Invocation

Node 1

Pass arguments to "ls".

Node 2

Pass arguments to "tree".

Node 3

Pass arguments to other adapters.

Node 4

Protect paths and arguments from unsafe shell evaluation.

Phase 3 — Validation

Node 1

Test spaces in paths.

Node 2

Test quoted arguments.

Node 3

Test special characters.

Node 4

Test multiple downstream flags.

Milestone 4 Completion Criteria

Commands such as:

cpath -ls hivecode -- -lah
cpath -tree hivecode -- -L 2

work reliably.

---

Milestone 5 — Configuration and Search Control

Goal

Allow users to control where and how CPath searches.

Phase 1 — Configuration System

Node 1

Create configuration loader.

Node 2

Create default configuration.

Node 3

Support XDG-compatible configuration path.

Node 4

Handle invalid configuration safely.

Phase 2 — Search Roots

Node 1

Support multiple search roots.

Node 2

Add search root.

Node 3

Remove search root.

Node 4

List configured roots.

Phase 3 — Ignore Rules

Node 1

Define ignored-path rules.

Node 2

Apply ignore rules during indexing.

Node 3

Support user-added exclusions.

Node 4

Provide sensible system defaults.

Milestone 5 Completion Criteria

Users can control what parts of their filesystem CPath indexes without modifying source code.

---

Milestone 6 — Smart Multiple-Match Resolution

Goal

Make ambiguous directory names easier to navigate.

Phase 1 — Better Result Display

Node 1

Number multiple results.

Node 2

Display compact home-relative paths where useful.

Node 3

Preserve copyable full-path commands.

Phase 2 — Interactive Selection

Node 1

Accept numbered user selection.

Node 2

Return selected path.

Node 3

Allow cancellation.

Node 4

Prevent invalid selections.

Phase 3 — Optional Fuzzy Selector Integration

Node 1

Detect "fzf".

Node 2

Expose "fzf" selection when available.

Node 3

Maintain built-in selection fallback.

Milestone 6 Completion Criteria

Multiple matches can be selected directly without requiring manual path copying.

---

Milestone 7 — Search Intelligence

Goal

Make CPath faster at finding the directory the user probably intends.

Phase 1 — Usage History

Node 1

Record successful directory selections.

Node 2

Store last-used timestamp.

Node 3

Store usage count.

Node 4

Allow history clearing.

Phase 2 — Ranking

Node 1

Rank by exact name.

Node 2

Rank by recent use.

Node 3

Rank by frequent use.

Node 4

Maintain deterministic tie-breaking.

Phase 3 — Fuzzy Name Matching

Node 1

Implement approximate-name search.

Node 2

Calculate match confidence.

Node 3

Display suggestions.

Node 4

Require confirmation for ambiguous fuzzy matches.

Milestone 7 Completion Criteria

CPath can suggest and rank likely destinations while remaining predictable and safe.

---

Milestone 8 — Bookmarks and User Shortcuts

Goal

Allow permanent user-defined path names.

Phase 1 — Bookmark Storage

Node 1

Define bookmark format.

Node 2

Save alias-to-path mapping.

Node 3

Load bookmarks during resolution.

Phase 2 — Bookmark Commands

Node 1

Create bookmark.

Node 2

List bookmarks.

Node 3

Remove bookmark.

Node 4

Handle duplicate bookmark names.

Phase 3 — Resolution Precedence

Node 1

Define bookmark precedence.

Node 2

Handle conflicts with directory names.

Node 3

Document resolution behavior.

Milestone 8 Completion Criteria

Users can create memorable permanent shortcuts to important directories.

---

Milestone 9 — Diagnostics and Maintenance

Goal

Make CPath self-diagnosable and easy to maintain.

Phase 1 — Doctor Command

Node 1

Implement:

cpath -doctor

Node 2

Check executable availability.

Node 3

Check shell integration.

Node 4

Check index.

Node 5

Check configuration.

Node 6

Check capability registry.

Phase 2 — Index Maintenance

Node 1

Detect missing indexed directories.

Node 2

Remove stale entries.

Node 3

Detect moved directories where practical.

Node 4

Support manual rebuild.

Phase 3 — Software Upgrade Separation

Node 1

Define software-update mechanism.

Node 2

Implement or reserve:

cpath -upgrade

Node 3

Keep local-data refresh under "-update".

Milestone 9 Completion Criteria

Users can identify and repair common CPath installation or indexing issues without manually inspecting internal files.

---

Milestone 10 — Multi-Shell Support

Goal

Expand CPath beyond Ubuntu Bash without changing the core resolver.

Phase 1 — Shell Abstraction

Node 1

Define shell bridge contract.

Node 2

Remove Bash-specific assumptions from core.

Node 3

Detect active shell where necessary.

Phase 2 — Zsh

Node 1

Create Zsh integration.

Node 2

Install Zsh hook.

Node 3

Test directory switching.

Phase 3 — Fish

Node 1

Create Fish integration.

Node 2

Install Fish hook.

Node 3

Test directory switching.

Milestone 10 Completion Criteria

The same CPath core can operate through supported Bash, Zsh, and Fish integrations.

---

Milestone 11 — Packaging and Distribution

Goal

Turn CPath into a publicly installable portfolio-quality Linux utility.

Phase 1 — Repository Hardening

Node 1

Finalize project structure.

Node 2

Add license.

Node 3

Add changelog.

Node 4

Add contributing guidance.

Phase 2 — Automated Testing

Node 1

Create unit-test suite.

Node 2

Create resolver tests.

Node 3

Create index tests.

Node 4

Create adapter tests.

Node 5

Create shell integration tests.

Phase 3 — CI

Node 1

Run tests automatically.

Node 2

Run lint/static checks.

Node 3

Test supported environments.

Phase 4 — Packaging

Node 1

Create release artifact.

Node 2

Create installation script.

Node 3

Create uninstall script.

Node 4

Validate clean-system installation.

Phase 5 — Documentation

Node 1

Create polished README.

Node 2

Document all commands.

Node 3

Document architecture.

Node 4

Add GIF/screenshots or terminal demonstrations.

Node 5

Document benchmark results.

Milestone 11 Completion Criteria

A new user can discover CPath, install it, understand it, use it, troubleshoot it, and uninstall it from the public repository.

---

27. Future / Optional Scope

These capabilities are deliberately outside the initial required build but remain compatible with the architecture.

filesystem event monitoring
automatic incremental index updates
project-type detection
Git repository awareness
remote filesystem support
SSH destination indexing
workspace groups
plugin API
custom user command adapters
directory tags
shell completion
natural-language destination search
cross-device bookmark synchronization
macOS support
Windows/WSL enhancements

They should only enter the active roadmap if their value justifies additional complexity.

---

28. Definition of Complete Product

CPath reaches its intended full-scope form when a Linux user can:

cpath projectname

from essentially anywhere in their shell and reach the correct directory without needing to remember its path.

They can also use the same directory resolution layer with existing tools:

cpath -ls projectname
cpath -tree projectname
cpath -code projectname

CPath understands the user's configured filesystem, detects the tools installed on the machine, resolves ambiguity safely, becomes faster through indexing and usage history, and remains lightweight enough to behave like a native shell utility rather than an application framework.

The defining idea remains:

Know the name. CPath handles the path.

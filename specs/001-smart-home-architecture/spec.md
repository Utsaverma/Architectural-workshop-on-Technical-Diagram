# Feature Specification: Smart Home Automation Architecture Package

**Feature Branch**: `main` (work is cut into task branches `task/TASK-nn-<slug>`, see `plans/`)

**Created**: 2026-12-01

**Status**: Draft (ready for planning)

**Input**: User description: "Deliver every requirement in `assignment.md`: a Diagram-as-Code architecture package for a Smart Home Automation System that serves Mobile and Web apps. It covers C4 Context, Container and Component diagrams, a 'switch ON a smart light' sequence diagram, and a deployment diagram, each with a rendered version and a preview. A bonus covers AI- and MCP-assisted generation, review and evolution, with notes."

> Requirement baseline: [`assignment.md`](../../assignment.md). IDs in brackets (e.g. `[C2-04]`) trace each item back to it. Nothing here widens its scope.

## User Scenarios & Testing *(mandatory)*

The "users" of this feature are the people who read the architecture package: the **workshop reviewer**, who checks it against the assignment, and the **engineers** who would build the Smart Home system from it. Each story delivers a reviewable slice of the package.

### User Story 1 - See the system's scope and building blocks (Priority: P1) 🎯 MVP

A reviewer opens the package and, from two diagrams, learns who uses the Smart Home system, which home devices and outside services it depends on, and which deployable parts it is made of: the mobile app, web app, gateway, services, data stores and message brokers.

**Why this priority**: The Context and Container views are the core C4 requirement. Every other diagram refines them. A package with only these two views already answers what the system is and what it is made of.

**Independent Test**: Open the Context and Container previews. Check that the system boundary, users, hub and devices, external services, both client apps, the gateway, services covering all five capabilities, the data stores and the message brokers are all present and labelled.

**Acceptance Scenarios**:

1. **Given** the Context view, **When** the reviewer reads it, **Then** they see one Smart Home system inside a boundary, with Homeowner and Household Member users, the Smart Home Hub and smart devices (lights, thermostats, switches), and at least the push-notification and identity services outside it [C1-01..04].
2. **Given** the Container view, **When** the reviewer traces each capability (control, real-time status, schedules and rules, remote control, notifications), **Then** at least one container serves each, and every container shows its technology [C2-01..09, FC-01..05].
3. **Given** either view, **When** the reviewer follows any arrow, **Then** the arrow has a label, and Container-level arrows name their protocol [GEN-04, C2-07].

---

### User Story 2 - Follow "switch ON a light" end to end (Priority: P2)

An engineer follows one command, from a user's tap in the mobile app through cloud processing, the home hub and the light, back to both the mobile and web apps showing the light as ON.

**Why this priority**: The sequence diagram is the only view that shows behaviour over time. It is where real-time confirmation to both clients is demonstrated, which is an explicit requirement.

**Independent Test**: Open the sequence preview. Find the command acceptance, authorization and validation, publish to the home, the hub-to-light exchange, the state report, and a status update reaching **both** the Mobile App and the Web App. Find a failure branch for an offline device.

**Acceptance Scenarios**:

1. **Given** the sequence view, **When** the engineer reads it top to bottom, **Then** it starts with a user action in the Mobile App and ends with confirmed ON state on both the Mobile App and the Web App [SEQ-01, SEQ-04].
2. **Given** the command step, **When** the engineer checks it, **Then** token validation, permission check, command validation, command tracking and the publish to the home are all present [SEQ-02].
3. **Given** the device is unreachable, **When** the engineer reads the failure branch, **Then** the command ends as failed or timed out and both clients are told. The light's shown state does not change [SEQ-06].

---

### User Story 3 - Understand inside the command-handling service (Priority: P3)

An engineer zooms into the service that handles device commands and sees its internal parts: intake, permission check, validation, dispatch, acknowledgement handling, command tracking, timeouts and event publishing. They also see how those parts connect to the gateway, broker and data store from the Container view.

**Why this priority**: The assignment needs one Component view. Choosing the command service makes it reinforce the sequence diagram.

**Independent Test**: Open the Component preview. Count five or more meaningful components inside the service boundary. Check that every element outside the boundary also appears in the Container view under the same name.

**Acceptance Scenarios**:

1. **Given** the Component view, **When** the engineer reads it, **Then** exactly one service is decomposed and its title names it [C3-01].
2. **Given** the components, **When** the engineer follows the labelled arrows, **Then** they can trace intake → authorize → validate → record → dispatch → acknowledge → publish the command outcome event, in the order the sequence diagram shows [C3-02, C3-04].
3. **Given** elements outside the boundary, **When** they are compared with the Container view, **Then** each matches a Container-view element by name [C3-03].

---

### User Story 4 - See where everything runs and where the trust boundaries are (Priority: P4)

An engineer or security reviewer sees where each part is hosted, where the message brokers live, and where the home network ends and the cloud begins, including how the hub reaches the cloud safely.

**Why this priority**: It is an explicit deliverable. It is the only view that shows network and security boundaries.

**Independent Test**: Open the deployment preview. Find the labelled zones (Home LAN, Internet, cloud edge, private application zone, private data zone), the placement of every Container-view element, both brokers, the external services, and the secured connection from home to cloud.

**Acceptance Scenarios**:

1. **Given** the deployment view, **When** the reviewer looks for the home/cloud boundary, **Then** labelled zones separate the home network from the cloud edge and the private cloud zones [DEP-03].
2. **Given** each Container-view element, **When** the reviewer searches the deployment view, **Then** it is placed on a runtime or managed service [DEP-01, DEP-02].
3. **Given** the hub-to-cloud link, **When** the reviewer reads its label, **Then** it says the connection is outbound-only, encrypted and mutually authenticated [DEP-04].

---

### User Story 5 - Use an AI assistant connected to tools to check and improve the design (Priority: P5, bonus)

The architect uses an AI assistant connected through MCP to a diagram tool to validate or render diagrams and to review the design for missing parts, bottlenecks and single points of failure. A human decides on each finding.

**Why this priority**: Bonus scope, built on top of the finished core package.

**Independent Test**: Open the AI & MCP notes. Find the MCP configuration (secrets redacted), evidence of at least one tool call that validated, rendered or changed a diagram, and a findings table with a decision for each finding.

**Acceptance Scenarios**:

1. **Given** the notes, **When** the reviewer checks the MCP section, **Then** it shows how the tool connection was configured and gives evidence of a real tool call and its result [AI-01, AI-04].
2. **Given** the review findings, **When** the reviewer reads them, **Then** each has a category (missing / bottleneck / single point of failure), a severity, a human decision, and the resulting change if accepted [AI-02, AI-05].

---

### User Story 6 - Evolve the design for offline local fallback (Priority: P6, bonus)

The architect evolves the design so that devices stay controllable and automations keep running on the home network when the cloud is unreachable, then resynchronize afterwards. The changed views sit beside the originals.

**Why this priority**: Bonus scope. It shows architectural change management.

**Independent Test**: Open the v2 previews and the before/after summary. Check that the local control path, the local automation, the reconnect sync and a "cloud unreachable" branch exist, and that the original views are unchanged.

**Acceptance Scenarios**:

1. **Given** the v2 views, **When** the cloud is unreachable, **Then** a local control path from a client on the home network to the devices through the hub is shown [AI-03].
2. **Given** the before/after summary, **When** the reviewer reads it, **Then** it lists every changed element and every affected view [AI-03].

---

### Edge Cases

- **A device is offline or does not acknowledge** a command. It is covered as a failure branch in the sequence view [SEQ-06].
- **Only one client is connected** when the state changes. Fan-out still targets every connected client of the home; a disconnected client sees the current state when it reconnects. The narrative notes this.
- **The primary diagram language lays out a C4 view unreadably.** The fallback text language is allowed (assignment.md D-01), with a recorded decision.
- **A name differs between views.** The gate rejects the change (one vocabulary, Constitution IV).
- **A render is stale** after a source edit. The gate rejects it (Constitution I).
- **The MCP server is unavailable or needs an account the human lacks.** AI-01 can be done without MCP (AI assistant only). AI-04 is then reported as a limitation in the notes, not faked.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The package MUST contain every diagram as a text source that renders without errors, with no image-only or GUI-only diagrams [GEN-01, GEN-05].
- **FR-002**: Every diagram MUST have a rendered image and a preview page with a 3–6 line narrative [GEN-02, GEN-07, DEL-02].
- **FR-003**: Every diagram MUST trace to the requirement IDs it satisfies, declared at the top of its source [GEN-09].
- **FR-004**: All views MUST use one shared vocabulary of element names [GEN-03].
- **FR-005**: The Context view MUST show the system boundary, users, hub and smart devices, and external services, with intent-labelled relationships and no internals [C1-01..06].
- **FR-006**: The Container view MUST show the Mobile App, Web App, API Gateway, backend services covering all five capabilities, data stores and message brokers, each with its technology, and protocol-labelled relationships [C2-01..09].
- **FR-007**: The Component view MUST decompose exactly one core service (the device command service) into five or more components, consistent with the Container view [C3-01..05].
- **FR-008**: The sequence view MUST show switching a light ON end to end: command processing, device communication, async acceptance vs confirmation, a failure branch, and real-time confirmation to both the Mobile and Web clients [SEQ-01..08].
- **FR-009**: The deployment view MUST show the hosting infrastructure, both message brokers, the client runtimes, the external services, labelled home/cloud trust zones and the connection security [DEP-01..08].
- **FR-010**: The package MUST include an architecture overview that walks through all views in order, and a README index with render instructions and tool versions [DEL-04, DEL-05, GEN-08].
- **FR-011**: *(Bonus)* The package MUST record AI-assisted generation or validation, an MCP tool interaction, an AI review with human decisions, and one architecture evolution with v2 views [AI-01..05].
- **FR-012**: *(Bonus)* The AI & MCP notes MUST cover the prompts used, AI-generated improvements, MCP setup, tools explored and limitations [DEL-03].
- **FR-013**: The package MUST NOT contain application code, C4 Level 4 / class diagrams, infrastructure code, or other items out of scope in `assignment.md` §3.2 [OOS-01..12].

### Key Entities *(include if feature involves data)*

- **Element**: a named architectural thing (person, software system, external system, container, component, broker, data store) with a canonical name, a diagram alias, a kind and a technology. It appears in one or more views.
- **View**: one diagram (Context, Container, Component, Sequence, Deployment, or a v2 variant). It has a source, a render and a preview, and declares the requirement IDs it satisfies.
- **Relationship**: a labelled connection or message between two elements in a view. From C2 down, it carries a protocol.
- **Capability**: one of FC-01..FC-05. Each must be visibly supported by the views listed in the coverage matrix (assignment.md §2.1).
- **Review Finding**: an AI or human observation about a view (missing / bottleneck / single point of failure), with a severity, a decision and a resulting change.
- **AI Interaction Record**: one logged AI-assisted step: request, suggestion, human decision, verification, artifacts.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of the MUST requirements in `assignment.md` §5 are demonstrably met, as shown by an all-pass Core section of the §12 Definition of Done.
- **SC-002**: 5 of 5 core views (Context, Container, Component, Sequence, Deployment) each have a source, a render produced from the current source, and a preview page.
- **SC-003**: 0 element-name mismatches across views, and 0 unlabelled relationships.
- **SC-004**: Every one of the 5 capabilities is visible in every view the coverage matrix marks for it (assignment.md §2.1).
- **SC-005**: A reviewer unfamiliar with the project can answer "who uses it, what it is made of, how a light is switched on, and where it runs" from the overview alone within 15 minutes.
- **SC-006**: *(Bonus)* At least 1 recorded MCP tool interaction, at least 3 review findings each with a human decision, and 1 evolved architecture with every affected view versioned.

## Assumptions

- The domain baseline in `assignment.md` §4 (A-01..A-10) holds: a hub-based home, outbound-only secured hub-to-cloud messaging, async commands, OAuth/OIDC identity, APNs/FCM push, a separate internal event bus, and a Git repository with GitHub Markdown previews.
- The defaults in `assignment.md` §9 (D-01..D-09) hold. Each can be overridden only with a recorded reason.
- The evolution topic for the bonus is offline local fallback. Multi-home role-based access is a stretch item.
- No submission format, rubric or deadline is given (assignment.md Q-01..Q-03). The package is a Git repository, and §12 is the rubric.
- The bonus MCP work depends on the human being able to enable a diagram MCP server. If they cannot, it is reported as a limitation.

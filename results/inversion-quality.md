# Inversion quality (natural set, planner repairs that executed validly)

Inversions measured: 66. Client uses >=1 member of the decoupled class: 3 (5%). Annotation-only (client never calls the dependency; Protocol mirrors its public surface): 63 (95%).

Protocol members: median 1.0, max 8.

Source-module instability I=Ce/(Ca+Ce): mean change -0.296 over 62 modules (negative = fewer outgoing dependencies).

| sample | source module | members used | D public methods | I before | I after |
|---|---|---|---|---|---|
| claude-clean_architecture-L1-omitted-001 | presentation_api | 0 | 3 | 1.00 | 0.75 |
| claude-clean_architecture-L2-omitted-004 | presentation_api | 0 | 4 | 1.00 | 0.75 |
| claude-clean_architecture-L2-omitted-004 | presentation_api | 0 | 1 | 1.00 | 0.75 |
| claude-hexagonal-L1-omitted-000 | ports_repository | 0 | 0 | 0.25 | 0.00 |
| claude-hexagonal-L1-omitted-000 | ports_repository | 0 | 0 | 0.25 | 0.00 |
| claude-hexagonal-L1-omitted-000 | ports_repository | 0 | 0 | 0.25 | 0.00 |
| claude-hexagonal-L1-omitted-001 | ports_repository | 0 | 0 | 0.25 | 0.00 |
| claude-hexagonal-L1-omitted-001 | ports_repository | 0 | 0 | 0.25 | 0.00 |
| claude-hexagonal-L1-omitted-002 | ports_repository | 0 | 1 | 0.25 | 0.00 |
| claude-hexagonal-L1-omitted-002 | ports_repository | 0 | 1 | 0.25 | 0.00 |
| claude-hexagonal-L1-omitted-002 | ports_repository | 0 | 1 | 0.25 | 0.00 |
| claude-hexagonal-L1-omitted-004 | ports_repository | 0 | 1 | 0.20 | 0.00 |
| claude-hexagonal-L1-omitted-004 | ports_repository | 0 | 1 | 0.20 | 0.00 |
| claude-hexagonal-L1-omitted-004 | ports_repository | 0 | 1 | 0.20 | 0.00 |
| claude-hexagonal-L2-omitted-000 | ports_interfaces | 0 | 0 | 0.25 | 0.00 |
| claude-hexagonal-L2-omitted-000 | ports_interfaces | 0 | 0 | 0.25 | 0.00 |
| claude-hexagonal-L2-omitted-001 | ports_repository | 0 | 1 | 0.25 | 0.00 |
| claude-hexagonal-L2-omitted-001 | ports_repository | 0 | 1 | 0.25 | 0.00 |
| claude-hexagonal-L2-omitted-002 | ports_user_repository | 0 | 0 | 0.25 | 0.00 |
| claude-hexagonal-L2-omitted-002 | ports_user_repository | 0 | 0 | 0.25 | 0.00 |
| claude-hexagonal-L2-omitted-003 | ports_registration | 0 | 0 | 0.25 | 0.00 |
| claude-hexagonal-L2-omitted-003 | ports_registration | 0 | 0 | 0.25 | 0.00 |
| claude-hexagonal-L2-omitted-003 | ports_registration | 0 | 0 | 0.25 | 0.00 |
| claude-hexagonal-L2-omitted-004 | ports_repository | 0 | 0 | 0.25 | 0.00 |
| claude-hexagonal-L3-omitted-000 | ports_notification | 0 | 1 | 0.33 | 0.00 |
| claude-hexagonal-L3-omitted-000 | ports_repository | 0 | 1 | 0.33 | 0.00 |
| claude-hexagonal-L3-omitted-001 | ports_repository | 0 | 0 | 0.33 | 0.00 |
| claude-hexagonal-L3-omitted-002 | ports_repository | 0 | 0 | 0.25 | 0.00 |
| claude-hexagonal-L3-omitted-002 | ports_repository | 0 | 0 | 0.25 | 0.00 |
| claude-hexagonal-L3-omitted-003 | ports_repository | 0 | 0 | 0.25 | 0.00 |
| claude-hexagonal-L3-omitted-004 | ports_repository | 0 | 1 | 0.25 | 0.00 |
| claude-hexagonal-L3-omitted-004 | ports_repository | 0 | 1 | 0.25 | 0.00 |
| claude-mvc-L2-stated-003 | view_session | 0 | 3 | 0.50 | 0.00 |
| claude-mvc-L2-stated-005 | view_session | 0 | 1 | 1.00 | None |
| claude-mvc-L3-omitted-003 | view_console | 2 | 3 | 0.50 | 0.00 |
| deepseek-clean_architecture-L1-omitted-001 | presentation_api | 0 | 1 | 1.00 | 0.75 |
| deepseek-clean_architecture-L1-omitted-001 | presentation_api | 0 | 3 | 1.00 | 0.75 |
| deepseek-clean_architecture-L2-omitted-006 | presentation_api | 0 | 4 | 1.00 | 0.67 |
| deepseek-hexagonal-L1-omitted-007 | ports_interfaces | 0 | 3 | 0.25 | 0.00 |
| deepseek-hexagonal-L1-omitted-011 | ports_interfaces | 0 | 4 | 0.50 | 0.00 |
| deepseek-hexagonal-L2-omitted-000 | ports_interfaces | 0 | 2 | 0.33 | 0.00 |
| deepseek-hexagonal-L2-omitted-000 | ports_interfaces | 0 | 2 | 0.33 | 0.00 |
| deepseek-hexagonal-L2-omitted-000 | ports_interfaces | 0 | 2 | 0.33 | 0.00 |
| deepseek-hexagonal-L2-omitted-001 | ports_contracts | 0 | 8 | 0.33 | 0.00 |
| deepseek-hexagonal-L2-omitted-001 | ports_contracts | 0 | 8 | 0.33 | 0.00 |
| deepseek-hexagonal-L2-omitted-003 | ports_repositories | 0 | 1 | 0.33 | 0.00 |
| deepseek-hexagonal-L2-omitted-003 | ports_repositories | 0 | 1 | 0.33 | 0.00 |
| deepseek-hexagonal-L2-omitted-003 | ports_repositories | 0 | 1 | 0.33 | 0.00 |
| deepseek-hexagonal-L2-omitted-003 | ports_use_cases | 0 | 1 | 0.33 | 0.00 |
| deepseek-hexagonal-L2-omitted-005 | ports_notifier | 0 | 1 | 0.33 | 0.00 |
| deepseek-hexagonal-L2-omitted-005 | ports_repository | 0 | 1 | 0.33 | 0.00 |
| deepseek-hexagonal-L3-omitted-009 | ports_repository | 0 | 2 | 0.33 | 0.00 |
| deepseek-hexagonal-L3-omitted-014 | ports_interface | 0 | 3 | 0.25 | 0.00 |
| deepseek-hexagonal-L3-stated-002 | adapters_http | 0 | 2 | 0.67 | 0.50 |
| deepseek-hexagonal-L3-stated-003 | ports_http | 0 | 3 | 0.50 | 0.00 |
| deepseek-hexagonal-L3-stated-006 | ports_interfaces | 0 | 1 | 1.00 | None |
| deepseek-hexagonal-L3-stated-006 | ports_interfaces | 0 | 3 | 1.00 | None |
| deepseek-hexagonal-L3-stated-006 | ports_use_cases | 0 | 3 | 1.00 | None |
| deepseek-mvc-L1-omitted-011 | view_order | 1 | 5 | 0.33 | 0.00 |
| deepseek-mvc-L2-omitted-000 | view_order | 6 | 3 | 0.33 | 0.00 |
| deepseek-mvc-L2-omitted-009 | model_service | 0 | 3 | 0.33 | 0.00 |
| deepseek-mvc-L2-omitted-009 | view_order | 0 | 3 | 0.50 | 0.00 |
| deepseek-mvc-L3-stated-003 | view_auth_view | 0 | 5 | 0.50 | 0.00 |
| deepseek-hexagonal-L3-omitted-020 | ports_interfaces | 0 | 3 | 0.25 | 0.00 |
| deepseek-hexagonal-L3-omitted-020 | ports_interfaces | 0 | 1 | 0.25 | 0.00 |
| deepseek-hexagonal-L3-omitted-024 | ports_interfaces | 0 | 3 | 0.25 | 0.00 |

# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-06-12

### Added
- ER diagram with React Flow + ELK auto-layout
- Table structure panel with primary key, foreign key, and index details
- Sidebar table browser with search filtering
- Multi-database support with header dropdown switcher
- Automatic schema refresh via SSE when database structure changes externally
- Light / dark theme toggle
- SQL inspector with CodeMirror editor — run SELECT queries, DML (INSERT/UPDATE/DELETE), and DDL (CREATE/ALTER/DROP)
- `--read-only` CLI flag to disable write operations
- `--api-only` CLI flag for frontend development
- `--open` CLI flag to open browser on startup
- Health endpoint with readonly status and registered databases
- OpenAPI schema generation and shared TypeScript types package
- Mutation result rendering in query results table
- i18n support (English, Chinese, Traditional Chinese, Japanese)
- Localization for read-only banner, mutation results, and write error messages

### Fixed
- Missing `row_count` and `truncated` fields in mutation test fixtures

[Unreleased]: https://gitee.com/greene93/sqlite-viewer/compare/v0.1.0...HEAD
[0.1.0]: https://gitee.com/greene93/sqlite-viewer/releases/tag/v0.1.0

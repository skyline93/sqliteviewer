import { render, screen } from "@testing-library/react";
import { I18nextProvider } from "react-i18next";
import { describe, expect, it } from "vitest";
import i18n from "@/i18n";
import { QueryResultsTable } from "@/features/inspector/QueryResultsTable";

function renderTable(
  props: React.ComponentProps<typeof QueryResultsTable>,
) {
  return render(
    <I18nextProvider i18n={i18n}>
      <QueryResultsTable {...props} />
    </I18nextProvider>,
  );
}

describe("QueryResultsTable", () => {
  it("renders mutation result with rows affected", () => {
    renderTable({
      result: {
        kind: "mutation",
        rows_affected: 3,
        row_count: 0,
        truncated: false,
        execution_ms: 1.2,
      },
      loading: false,
      error: null,
    });

    expect(screen.getByText(/Statement executed successfully/i)).toBeInTheDocument();
    expect(screen.getByText(/3 rows affected/i)).toBeInTheDocument();
  });

  it("renders result set table", () => {
    renderTable({
      result: {
        kind: "result_set",
        columns: ["id"],
        rows: [{ id: 1 }],
        row_count: 1,
        truncated: false,
        execution_ms: 0.5,
      },
      loading: false,
      error: null,
    });

    expect(screen.getByText("id")).toBeInTheDocument();
    expect(screen.getByText("1")).toBeInTheDocument();
  });
});

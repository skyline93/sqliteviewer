import { useMemo } from "react";
import { keymap } from "@codemirror/view";
import { sql } from "@codemirror/lang-sql";
import { oneDark } from "@codemirror/theme-one-dark";
import CodeMirror from "@uiw/react-codemirror";
import { useTheme } from "@/app/providers/ThemeProvider";

interface SqlEditorProps {
  value: string;
  onChange: (value: string) => void;
  onRun: () => void;
  disabled?: boolean;
}

export function SqlEditor({ value, onChange, onRun, disabled }: SqlEditorProps) {
  const { theme } = useTheme();

  const extensions = useMemo(
    () => [
      sql(),
      keymap.of([
        {
          key: "Mod-Enter",
          run: () => {
            onRun();
            return true;
          },
        },
      ]),
    ],
    [onRun],
  );

  return (
    <CodeMirror
      value={value}
      height="100%"
      minHeight="160px"
      theme={theme === "dark" ? oneDark : "light"}
      extensions={extensions}
      onChange={onChange}
      editable={!disabled}
      basicSetup={{
        lineNumbers: true,
        foldGutter: true,
        highlightActiveLine: true,
        bracketMatching: true,
      }}
      className="h-full overflow-hidden rounded-md border text-sm [&_.cm-editor]:h-full [&_.cm-scroller]:font-mono"
    />
  );
}

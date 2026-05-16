import { Component, type ErrorInfo, type ReactNode } from "react";

interface Props {
  children: ReactNode;
}

interface State {
  error: Error | null;
}

export class ErrorBoundary extends Component<Props, State> {
  override state: State = { error: null };

  static getDerivedStateFromError(error: Error): State {
    return { error };
  }

  override componentDidCatch(error: Error, info: ErrorInfo): void {
    // POC: console-only. Real MVP would forward to backend audit log.
    // eslint-disable-next-line no-console
    console.error("ErrorBoundary caught:", error, info.componentStack);
  }

  override render(): ReactNode {
    if (this.state.error) {
      return (
        <div
          role="alert"
          className="m-6 max-w-2xl rounded border border-red-300 bg-red-50 p-4 text-red-900"
        >
          <h2 className="text-lg font-semibold">Something went wrong.</h2>
          <p className="mt-1 text-sm">{this.state.error.message}</p>
          <button
            type="button"
            className="mt-3 rounded bg-red-700 px-3 py-1 text-sm text-white hover:bg-red-800"
            onClick={() => this.setState({ error: null })}
          >
            Try again
          </button>
        </div>
      );
    }
    return this.props.children;
  }
}

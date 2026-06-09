import { Skeleton } from "@/components/ui/skeleton";

export function TableSkeleton({ columns, rows = 5 }: { columns: number; rows?: number }) {
  return (
    <tbody className="divide-y divide-border">
      {Array.from({ length: rows }).map((_, row) => (
        <tr key={row}>
          {Array.from({ length: columns }).map((__, column) => (
            <td key={column} className="px-4 py-3">
              <Skeleton className={column === 0 ? "h-4 w-40" : "h-4 w-24"} />
            </td>
          ))}
        </tr>
      ))}
    </tbody>
  );
}

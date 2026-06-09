import { createFileRoute } from "@tanstack/react-router";
import { useState } from "react";
import { PageHeader } from "@/components/page-header";
import { StatusBadge } from "@/components/status-badge";
import { TableSkeleton } from "@/components/table-skeleton";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Dialog, DialogContent, DialogFooter, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { Label } from "@/components/ui/label";
import { Sheet, SheetContent, SheetHeader, SheetTitle } from "@/components/ui/sheet";
import { Plus } from "lucide-react";
import { useOrganizations } from "@/lib/command-center-api";
import { RequirePermission, useAuth } from "@/lib/auth";

export const Route = createFileRoute("/organizations")({
  head: () => ({ meta: [{ title: "Organizations — SWGI" }] }),
  component: Organizations,
});

function Organizations() {
  return (
    <RequirePermission permission="org:read">
      <OrganizationsContent />
    </RequirePermission>
  );
}

function OrganizationsContent() {
  const [q, setQ] = useState("");
  const { data: orgs, isFetching } = useOrganizations();
  const [active, setActive] = useState<(typeof orgs)[number] | null>(null);
  const auth = useAuth();
  const canWrite = auth.can("org:write");
  const filtered = orgs.filter((o) => o.name.toLowerCase().includes(q.toLowerCase()));
  return (
    <>
      <PageHeader
        title="Organizations"
        description="Tenant boundaries · isolated execution and metering"
        actions={canWrite ? (
          <Dialog>
            <DialogTrigger asChild>
              <Button size="sm"><Plus className="mr-1 h-4 w-4" />New organization</Button>
            </DialogTrigger>
            <DialogContent>
              <DialogHeader><DialogTitle>Create organization</DialogTitle></DialogHeader>
              <div className="space-y-3 text-sm">
                <div><Label>Name</Label><Input placeholder="Acme Corp" /></div>
                <div><Label>Plan</Label><Input placeholder="Starter / Growth / Enterprise" /></div>
                <p className="text-xs text-muted-foreground">A new tenant boundary will be provisioned with isolated signing keys.</p>
              </div>
              <DialogFooter><Button>Create</Button></DialogFooter>
            </DialogContent>
          </Dialog>
        ) : undefined}
      />
      <div className="space-y-4 p-6">
        <div className="flex gap-2">
          <Input placeholder="Search organizations…" value={q} onChange={(e) => setQ(e.target.value)} className="max-w-sm h-8" />
        </div>
        <Card className="p-0">
          <table className="w-full text-xs">
            <thead className="bg-muted/40 text-[10px] uppercase tracking-wider text-muted-foreground">
              <tr><th className="px-4 py-2 text-left">Organization</th><th className="px-4 py-2 text-left">Plan</th><th className="px-4 py-2 text-left">Status</th><th className="px-4 py-2 text-right">Clusters</th><th className="px-4 py-2 text-right">Monthly executions</th><th className="px-4 py-2"></th></tr>
            </thead>
            {isFetching && orgs.length === 0 ? (
              <TableSkeleton columns={6} rows={4} />
            ) : (
              <tbody className="divide-y divide-border">
                {filtered.map((o) => (
                  <tr key={o.id} className="hover:bg-muted/30">
                    <td className="px-4 py-2"><div className="font-medium text-foreground">{o.name}</div><div className="font-mono text-[10px] text-muted-foreground">{o.id}</div></td>
                    <td className="px-4 py-2 text-muted-foreground">{o.plan}</td>
                    <td className="px-4 py-2"><StatusBadge dot variant={o.status === "active" ? "success" : o.status === "trial" ? "info" : "destructive"}>{o.status}</StatusBadge></td>
                    <td className="px-4 py-2 text-right tabular-nums">{o.clusters}</td>
                    <td className="px-4 py-2 text-right tabular-nums">{o.monthlyExecutions.toLocaleString()}</td>
                    <td className="px-4 py-2 text-right"><Button size="sm" variant="ghost" onClick={() => setActive(o)}>Open</Button></td>
                  </tr>
                ))}
              </tbody>
            )}
          </table>
        </Card>
      </div>

      <Sheet open={!!active} onOpenChange={(open) => !open && setActive(null)}>
        <SheetContent className="w-[480px] overflow-y-auto sm:max-w-md">
          <SheetHeader>
            <SheetTitle className="text-sm">Organization detail</SheetTitle>
          </SheetHeader>
          {active && (
            <div className="mt-4 space-y-4 text-xs">
              <div className="flex items-start justify-between gap-3">
                <div className="min-w-0">
                  <div className="text-sm font-medium text-foreground">{active.name}</div>
                  <div className="truncate font-mono text-[11px] text-muted-foreground">{active.id}</div>
                </div>
                <StatusBadge dot variant={active.status === "active" ? "success" : active.status === "trial" ? "info" : "destructive"}>{active.status}</StatusBadge>
              </div>
              <div className="grid grid-cols-2 gap-2">
                <Meta label="Plan" value={active.plan} />
                <Meta label="Status" value={active.status} />
                <Meta label="Clusters" value={active.clusters.toLocaleString()} />
                <Meta label="Monthly executions" value={active.monthlyExecutions.toLocaleString()} />
              </div>
              <div className="rounded-md border border-info/20 bg-info/5 p-3 text-info">
                This tenant boundary scopes customer users, API keys, clusters, receipts, usage, and audit history.
              </div>
            </div>
          )}
        </SheetContent>
      </Sheet>
    </>
  );
}

function Meta({ label, value }: { label: string; value: React.ReactNode }) {
  return (
    <div className="rounded-md border border-border bg-muted/20 p-2">
      <div className="text-[10px] uppercase tracking-wider text-muted-foreground">{label}</div>
      <div className="mt-0.5 text-foreground">{value}</div>
    </div>
  );
}

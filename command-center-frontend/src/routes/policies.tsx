import { createFileRoute } from "@tanstack/react-router";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useMemo, useState } from "react";
import { PageHeader } from "@/components/page-header";
import { TableSkeleton } from "@/components/table-skeleton";
import { Card } from "@/components/ui/card";
import { StatusBadge } from "@/components/status-badge";
import { Button } from "@/components/ui/button";
import { Dialog, DialogContent, DialogFooter, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Plus, SlidersHorizontal } from "lucide-react";
import { createPolicy, updatePolicy, useOrganizations, usePolicies, type PolicyInput } from "@/lib/command-center-api";
import { useAuth } from "@/lib/auth";

export const Route = createFileRoute("/policies")({
  head: () => ({ meta: [{ title: "Policies — SWGI" }] }),
  component: Policies,
});

const DEFAULT_RULES = {
  actions: ["kubernetes.apply"],
  enforcement_mode: "receipt_required",
  receipt_integrity: "HIGH",
};

function Policies() {
  const { data: policies, isFetching } = usePolicies();
  const { data: orgs } = useOrganizations();
  const auth = useAuth();
  const queryClient = useQueryClient();
  const [open, setOpen] = useState(false);
  const [editing, setEditing] = useState<(typeof policies)[number] | null>(null);
  const [form, setForm] = useState<PolicyInput>({
    policyId: "",
    displayName: "",
    description: "",
    version: "1.0",
    active: true,
    policyType: auth.user?.role === "platform_admin" ? "platform" : "tenant",
    orgId: auth.user?.orgId || "",
    rules: DEFAULT_RULES,
  });
  const [rulesText, setRulesText] = useState(JSON.stringify(DEFAULT_RULES, null, 2));
  const [rulesError, setRulesError] = useState("");

  const canCreatePlatform = auth.user?.role === "platform_admin";
  const canCreateTenant = auth.user?.role === "platform_admin" || auth.user?.role === "org_admin";
  const availableOrgs = auth.user?.orgId ? orgs.filter((org) => org.id === auth.user?.orgId) : orgs.filter((org) => org.id !== "platform-default");
  const selectedOrgId = form.orgId || availableOrgs[0]?.id || "";

  const createMutation = useMutation({
    mutationFn: () => {
      const rules = parseRules();
      return createPolicy({ ...form, orgId: selectedOrgId, rules });
    },
    onSuccess: () => {
      resetDialog(false);
      void queryClient.invalidateQueries({ queryKey: ["command-center", "policies"] });
    },
  });
  const updateMutation = useMutation({
    mutationFn: () => {
      const rules = parseRules();
      return updatePolicy({
        policyId: editing?.id || "",
        displayName: form.displayName,
        description: form.description,
        version: form.version,
        active: form.active,
        rules,
      });
    },
    onSuccess: () => {
      resetDialog(false);
      void queryClient.invalidateQueries({ queryKey: ["command-center", "policies"] });
    },
  });

  const visiblePolicies = useMemo(() => policies, [policies]);

  function parseRules() {
    try {
      const parsed = JSON.parse(rulesText || "{}");
      setRulesError("");
      return parsed;
    } catch {
      setRulesError("Rules must be valid JSON.");
      throw new Error("Rules must be valid JSON");
    }
  }

  function resetDialog(nextOpen: boolean) {
    setOpen(nextOpen);
    if (!nextOpen) {
      setEditing(null);
      createMutation.reset();
      updateMutation.reset();
      setRulesError("");
      const policyType = auth.user?.role === "platform_admin" ? "platform" : "tenant";
      setForm({
        policyId: "",
        displayName: "",
        description: "",
        version: "1.0",
        active: true,
        policyType,
        orgId: auth.user?.orgId || "",
        rules: DEFAULT_RULES,
      });
      setRulesText(JSON.stringify(DEFAULT_RULES, null, 2));
    }
  }

  function startEdit(policy: (typeof policies)[number]) {
    setEditing(policy);
    setForm({
      policyId: policy.id,
      displayName: policy.name,
      description: policy.description,
      version: policy.version,
      active: policy.active,
      policyType: policy.type === "platform" ? "platform" : "tenant",
      orgId: policy.scope === "platform-default" ? "" : policy.scope,
      rules: policy.rules,
    });
    setRulesText(JSON.stringify(policy.rules || {}, null, 2));
    setOpen(true);
  }

  function startCustomize(policy: (typeof policies)[number]) {
    const orgId = selectedOrgId || auth.user?.orgId || "";
    setEditing(null);
    setForm({
      policyId: `${orgId}.${policy.id}.custom`,
      displayName: `${policy.name} Custom`,
      description: policy.description,
      version: policy.version,
      active: true,
      policyType: "tenant",
      orgId,
      rules: policy.rules,
    });
    setRulesText(JSON.stringify(policy.rules || DEFAULT_RULES, null, 2));
    setOpen(true);
  }

  const submitLabel = editing ? "Save policy" : "Create policy";
  const pending = createMutation.isPending || updateMutation.isPending;

  return (
    <>
      <PageHeader
        title="Policies"
        description="Governance rules evaluated before each Trust Receipt is issued"
        actions={canCreateTenant ? (
          <Dialog open={open} onOpenChange={resetDialog}>
            <DialogTrigger asChild>
              <Button size="sm"><Plus className="mr-1 h-4 w-4" />New policy</Button>
            </DialogTrigger>
            <DialogContent className="max-w-2xl">
              <DialogHeader><DialogTitle>{editing ? "Edit policy" : "Create policy"}</DialogTitle></DialogHeader>
              <form
                className="space-y-3 text-sm"
                onSubmit={(event) => {
                  event.preventDefault();
                  if (editing) updateMutation.mutate();
                  else createMutation.mutate();
                }}
              >
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <Label>Policy ID</Label>
                    <Input value={form.policyId} onChange={(event) => setForm({ ...form, policyId: event.target.value })} disabled={Boolean(editing)} required />
                  </div>
                  <div>
                    <Label>Version</Label>
                    <Input value={form.version} onChange={(event) => setForm({ ...form, version: event.target.value })} required />
                  </div>
                </div>
                <div><Label>Name</Label><Input value={form.displayName} onChange={(event) => setForm({ ...form, displayName: event.target.value })} required /></div>
                <div><Label>Description</Label><Input value={form.description} onChange={(event) => setForm({ ...form, description: event.target.value })} /></div>
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <Label>Scope</Label>
                    <Select value={form.policyType} onValueChange={(value) => setForm({ ...form, policyType: value as PolicyInput["policyType"] })} disabled={Boolean(editing) || !canCreatePlatform}>
                      <SelectTrigger><SelectValue /></SelectTrigger>
                      <SelectContent>
                        {canCreatePlatform && <SelectItem value="platform">Platform template</SelectItem>}
                        <SelectItem value="tenant">Tenant custom policy</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                  <div>
                    <Label>Organization</Label>
                    <Select value={selectedOrgId} onValueChange={(value) => setForm({ ...form, orgId: value })} disabled={Boolean(editing) || form.policyType === "platform" || availableOrgs.length <= 1}>
                      <SelectTrigger><SelectValue placeholder="Select org" /></SelectTrigger>
                      <SelectContent>
                        {availableOrgs.map((org) => <SelectItem key={org.id} value={org.id}>{org.name}</SelectItem>)}
                      </SelectContent>
                    </Select>
                  </div>
                </div>
                <label className="flex items-center gap-2 text-xs text-muted-foreground">
                  <input type="checkbox" checked={form.active} onChange={(event) => setForm({ ...form, active: event.target.checked })} />
                  Active
                </label>
                <div>
                  <Label>Rules JSON</Label>
                  <textarea
                    value={rulesText}
                    onChange={(event) => setRulesText(event.target.value)}
                    className="mt-1 min-h-40 w-full rounded-md border border-input bg-background px-3 py-2 font-mono text-xs outline-none focus-visible:ring-1 focus-visible:ring-ring"
                  />
                </div>
                {rulesError && <div className="rounded-md border border-destructive/30 bg-destructive/10 px-3 py-2 text-xs text-destructive">{rulesError}</div>}
                {(createMutation.isError || updateMutation.isError) && <div className="rounded-md border border-destructive/30 bg-destructive/10 px-3 py-2 text-xs text-destructive">Policy could not be saved.</div>}
                <DialogFooter><Button type="submit" disabled={pending || !form.policyId || !form.displayName || (form.policyType === "tenant" && !selectedOrgId)}>{pending ? "Saving..." : submitLabel}</Button></DialogFooter>
              </form>
            </DialogContent>
          </Dialog>
        ) : undefined}
      />
      <div className="space-y-4 p-6">
        <Card className="p-0">
          <table className="w-full text-xs">
            <thead className="bg-muted/40 text-[10px] uppercase tracking-wider text-muted-foreground">
              <tr><th className="px-4 py-2 text-left">Policy</th><th className="px-4 py-2 text-left">Scope</th><th className="px-4 py-2 text-left">Type</th><th className="px-4 py-2 text-right">Attached</th><th className="px-4 py-2 text-left">Version</th><th className="px-4 py-2 text-left">Status</th><th className="px-4 py-2 text-right"></th></tr>
            </thead>
            {isFetching && policies.length === 0 ? (
              <TableSkeleton columns={7} rows={4} />
            ) : (
              <tbody className="divide-y divide-border">
                {visiblePolicies.map((p) => {
                  const canEdit = p.editable && (auth.user?.role === "platform_admin" || (auth.user?.role === "org_admin" && p.scope === auth.user.orgId));
                  const canCustomize = p.type === "platform" && canCreateTenant && availableOrgs.length > 0;
                  return (
                    <tr key={`${p.scope}-${p.id}`} className="hover:bg-muted/30">
                      <td className="px-4 py-2"><div className="font-medium">{p.name}</div><div className="font-mono text-[10px] text-muted-foreground">{p.id}</div></td>
                      <td className="px-4 py-2 text-muted-foreground">{p.scope}</td>
                      <td className="px-4 py-2"><StatusBadge variant={p.type === "platform" ? "info" : "muted"}>{p.type}</StatusBadge></td>
                      <td className="px-4 py-2 text-right tabular-nums">{p.attached}</td>
                      <td className="px-4 py-2 tabular-nums text-muted-foreground">v{p.version}</td>
                      <td className="px-4 py-2"><StatusBadge dot variant={p.active === false ? "muted" : "success"}>{p.active === false ? "inactive" : "enforced"}</StatusBadge></td>
                      <td className="px-4 py-2 text-right">
                        {canEdit ? <Button size="sm" variant="ghost" onClick={() => startEdit(p)}><SlidersHorizontal className="mr-1 h-3.5 w-3.5" />Edit</Button> : null}
                        {!canEdit && canCustomize ? <Button size="sm" variant="ghost" onClick={() => startCustomize(p)}>Customize</Button> : null}
                      </td>
                    </tr>
                  );
                })}
                {visiblePolicies.length === 0 && (
                  <tr><td colSpan={7} className="px-4 py-8 text-center text-xs text-muted-foreground">No policies have been created yet.</td></tr>
                )}
              </tbody>
            )}
          </table>
        </Card>
      </div>
    </>
  );
}

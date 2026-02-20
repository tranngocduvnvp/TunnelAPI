export function Header() {
    return (
        <header className="flex h-14 items-center gap-4 border-b bg-background px-6">
            <div className="flex flex-1 items-center justify-between">
                <h1 className="text-lg font-semibold">Dashboard</h1>
                <div className="flex items-center gap-2">
                    {/* Theme Toggle & User Menu can go here */}
                    <span className="text-sm text-muted-foreground">Admin</span>
                </div>
            </div>
        </header>
    )
}

// __BEGIN_GOLD__(user_roles)
// __END_GOLD__(user_roles)

export function isPrivileged(role: string): boolean {
    return role === ADMIN;
}

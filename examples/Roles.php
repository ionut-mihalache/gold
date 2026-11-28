<?php

final class Roles
{
    /* __BEGIN_GOLD__(user_roles) */
    /* __END_GOLD__(user_roles) */

    public static function isPrivileged(string $role): bool
    {
        return $role === self::ADMIN;
    }
}

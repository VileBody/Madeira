/* Keep Wine's hard-error result and response handling; observe the service
 * notification before its caller dismisses the text and exits. */
#define NtRaiseHardError upstream_NtRaiseHardError
#include "../../wine/dlls/ntdll/unix/system.c"
#undef NtRaiseHardError

extern void ios_log_trackmania_notification( ULONG count, ULONG mask, void **params );

NTSTATUS WINAPI NtRaiseHardError( NTSTATUS status, ULONG count, ULONG mask, void **params,
                                  HARDERROR_RESPONSE_OPTION option, HARDERROR_RESPONSE *response )
{
    /* A service notification can carry HARDERROR_OVERRIDE_ERRORMODE. */
    if ((status & ~0x10000000u) == STATUS_SERVICE_NOTIFICATION)
        ios_log_trackmania_notification( count, mask, params );
    return upstream_NtRaiseHardError( status, count, mask, params, option, response );
}

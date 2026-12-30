/* jump thunks for the forwarded exports (generated) */
    .text
    .globl fwd_DllCanUnloadNow
fwd_DllCanUnloadNow:
    jmp *ptr_DllCanUnloadNow(%rip)
    .globl fwd_DllGetClassObject
fwd_DllGetClassObject:
    jmp *ptr_DllGetClassObject(%rip)
    .globl fwd_DllRegisterServer
fwd_DllRegisterServer:
    jmp *ptr_DllRegisterServer(%rip)
    .globl fwd_DllUnregisterServer
fwd_DllUnregisterServer:
    jmp *ptr_DllUnregisterServer(%rip)
    .globl fwd_WinHttpCheckPlatform
fwd_WinHttpCheckPlatform:
    jmp *ptr_WinHttpCheckPlatform(%rip)
    .globl fwd_WinHttpConnect
fwd_WinHttpConnect:
    jmp *ptr_WinHttpConnect(%rip)
    .globl fwd_WinHttpCrackUrl
fwd_WinHttpCrackUrl:
    jmp *ptr_WinHttpCrackUrl(%rip)
    .globl fwd_WinHttpCreateProxyResolver
fwd_WinHttpCreateProxyResolver:
    jmp *ptr_WinHttpCreateProxyResolver(%rip)
    .globl fwd_WinHttpCreateUrl
fwd_WinHttpCreateUrl:
    jmp *ptr_WinHttpCreateUrl(%rip)
    .globl fwd_WinHttpDetectAutoProxyConfigUrl
fwd_WinHttpDetectAutoProxyConfigUrl:
    jmp *ptr_WinHttpDetectAutoProxyConfigUrl(%rip)
    .globl fwd_WinHttpFreeProxyResult
fwd_WinHttpFreeProxyResult:
    jmp *ptr_WinHttpFreeProxyResult(%rip)
    .globl fwd_WinHttpFreeProxyResultEx
fwd_WinHttpFreeProxyResultEx:
    jmp *ptr_WinHttpFreeProxyResultEx(%rip)
    .globl fwd_WinHttpFreeProxySettings
fwd_WinHttpFreeProxySettings:
    jmp *ptr_WinHttpFreeProxySettings(%rip)
    .globl fwd_WinHttpGetDefaultProxyConfiguration
fwd_WinHttpGetDefaultProxyConfiguration:
    jmp *ptr_WinHttpGetDefaultProxyConfiguration(%rip)
    .globl fwd_WinHttpGetIEProxyConfigForCurrentUser
fwd_WinHttpGetIEProxyConfigForCurrentUser:
    jmp *ptr_WinHttpGetIEProxyConfigForCurrentUser(%rip)
    .globl fwd_WinHttpGetProxyForUrl
fwd_WinHttpGetProxyForUrl:
    jmp *ptr_WinHttpGetProxyForUrl(%rip)
    .globl fwd_WinHttpGetProxyForUrlEx
fwd_WinHttpGetProxyForUrlEx:
    jmp *ptr_WinHttpGetProxyForUrlEx(%rip)
    .globl fwd_WinHttpGetProxyForUrlEx2
fwd_WinHttpGetProxyForUrlEx2:
    jmp *ptr_WinHttpGetProxyForUrlEx2(%rip)
    .globl fwd_WinHttpGetProxyResult
fwd_WinHttpGetProxyResult:
    jmp *ptr_WinHttpGetProxyResult(%rip)
    .globl fwd_WinHttpGetProxyResultEx
fwd_WinHttpGetProxyResultEx:
    jmp *ptr_WinHttpGetProxyResultEx(%rip)
    .globl fwd_WinHttpGetProxySettingsVersion
fwd_WinHttpGetProxySettingsVersion:
    jmp *ptr_WinHttpGetProxySettingsVersion(%rip)
    .globl fwd_WinHttpOpen
fwd_WinHttpOpen:
    jmp *ptr_WinHttpOpen(%rip)
    .globl fwd_WinHttpQueryAuthSchemes
fwd_WinHttpQueryAuthSchemes:
    jmp *ptr_WinHttpQueryAuthSchemes(%rip)
    .globl fwd_WinHttpQueryDataAvailable
fwd_WinHttpQueryDataAvailable:
    jmp *ptr_WinHttpQueryDataAvailable(%rip)
    .globl fwd_WinHttpQueryHeaders
fwd_WinHttpQueryHeaders:
    jmp *ptr_WinHttpQueryHeaders(%rip)
    .globl fwd_WinHttpQueryOption
fwd_WinHttpQueryOption:
    jmp *ptr_WinHttpQueryOption(%rip)
    .globl fwd_WinHttpReadProxySettings
fwd_WinHttpReadProxySettings:
    jmp *ptr_WinHttpReadProxySettings(%rip)
    .globl fwd_WinHttpReceiveResponse
fwd_WinHttpReceiveResponse:
    jmp *ptr_WinHttpReceiveResponse(%rip)
    .globl fwd_WinHttpResetAutoProxy
fwd_WinHttpResetAutoProxy:
    jmp *ptr_WinHttpResetAutoProxy(%rip)
    .globl fwd_WinHttpSetCredentials
fwd_WinHttpSetCredentials:
    jmp *ptr_WinHttpSetCredentials(%rip)
    .globl fwd_WinHttpSetDefaultProxyConfiguration
fwd_WinHttpSetDefaultProxyConfiguration:
    jmp *ptr_WinHttpSetDefaultProxyConfiguration(%rip)
    .globl fwd_WinHttpSetOption
fwd_WinHttpSetOption:
    jmp *ptr_WinHttpSetOption(%rip)
    .globl fwd_WinHttpSetStatusCallback
fwd_WinHttpSetStatusCallback:
    jmp *ptr_WinHttpSetStatusCallback(%rip)
    .globl fwd_WinHttpSetTimeouts
fwd_WinHttpSetTimeouts:
    jmp *ptr_WinHttpSetTimeouts(%rip)
    .globl fwd_WinHttpTimeFromSystemTime
fwd_WinHttpTimeFromSystemTime:
    jmp *ptr_WinHttpTimeFromSystemTime(%rip)
    .globl fwd_WinHttpTimeToSystemTime
fwd_WinHttpTimeToSystemTime:
    jmp *ptr_WinHttpTimeToSystemTime(%rip)
    .globl fwd_WinHttpWebSocketClose
fwd_WinHttpWebSocketClose:
    jmp *ptr_WinHttpWebSocketClose(%rip)
    .globl fwd_WinHttpWebSocketCompleteUpgrade
fwd_WinHttpWebSocketCompleteUpgrade:
    jmp *ptr_WinHttpWebSocketCompleteUpgrade(%rip)
    .globl fwd_WinHttpWebSocketQueryCloseStatus
fwd_WinHttpWebSocketQueryCloseStatus:
    jmp *ptr_WinHttpWebSocketQueryCloseStatus(%rip)
    .globl fwd_WinHttpWebSocketReceive
fwd_WinHttpWebSocketReceive:
    jmp *ptr_WinHttpWebSocketReceive(%rip)
    .globl fwd_WinHttpWebSocketSend
fwd_WinHttpWebSocketSend:
    jmp *ptr_WinHttpWebSocketSend(%rip)
    .globl fwd_WinHttpWebSocketShutdown
fwd_WinHttpWebSocketShutdown:
    jmp *ptr_WinHttpWebSocketShutdown(%rip)
    .globl fwd_WinHttpWriteData
fwd_WinHttpWriteData:
    jmp *ptr_WinHttpWriteData(%rip)
    .globl fwd_WinHttpWriteProxySettings
fwd_WinHttpWriteProxySettings:
    jmp *ptr_WinHttpWriteProxySettings(%rip)
    .globl fwd_WinHttpReadData
fwd_WinHttpReadData:
    jmp *ptr_WinHttpReadData(%rip)
    .globl fwd_WinHttpCloseHandle
fwd_WinHttpCloseHandle:
    jmp *ptr_WinHttpCloseHandle(%rip)

#include "../uid_runtime.cpp"
#include <cstdlib>
#include <iostream>

namespace fake_uid {
std::string Tr(std::string_view, std::string_view fallback) { return std::string(fallback); }
void LogFailure(std::string_view error) { std::cerr << error << '\n'; }
}
using namespace fake_uid;
using namespace cabbird::sdk::il2cpp;
template<class T> T* Id(std::uintptr_t value) { return reinterpret_cast<T*>(value); }
static std::u16string current = u"UID: 987654321", pending;
static std::uint64_t identity = 987654321;
static bool alive = true;
static int writes{}, released{}, passed{};
static CabbirdIl2CppApiV1 api{};
static void Check(bool condition, const char* message) {
    if (!condition) { std::cerr << "FAIL " << message << '\n'; std::exit(1); }
    ++passed; std::cout << "PASS " << message << '\n';
}
static Il2CppObject* CABBIRD_CALL Invoke(const MethodInfo* method, void*, void** args, Il2CppObject** exception) {
    *exception = nullptr;
    switch (reinterpret_cast<std::uintptr_t>(method)) {
    case 1: return Id<Il2CppObject>(5);
    case 2: return Id<Il2CppObject>(6);
    case 3: {
        const auto text = std::string("UID: ") + std::to_string(identity);
        current.assign(text.begin(), text.end()); return nullptr;
    }
    case 4: return Id<Il2CppObject>(4);
    case 5: Check(args && args[0] == Id<Il2CppObject>(7), "setter receives managed string"); current = pending; ++writes; return nullptr;
    default: std::abort();
    }
}
static void* CABBIRD_CALL Unbox(Il2CppObject* object) {
    return object == Id<Il2CppObject>(5) ? static_cast<void*>(&alive) : static_cast<void*>(&identity);
}
static CabbirdStatusV1 CABBIRD_CALL WithRuntime(void*, CabbirdIl2CppCallbackV1 callback, void* user) { return callback(user, &api); }
static CabbirdStatusV1 CABBIRD_CALL ReleaseHandles(void*, const CabbirdIl2CppGCHandleV1*, std::size_t count) { released += static_cast<int>(count); return cabbird::sdk::Ok(); }
int main() {
    api.struct_size = sizeof(api); api.api_version = 1;
    api.il2cpp_runtime_invoke = Invoke; api.il2cpp_object_unbox = Unbox;
    api.il2cpp_field_static_get_value = [](FieldInfo*, void* out) { *static_cast<Il2CppObject**>(out) = Id<Il2CppObject>(3); };
    api.il2cpp_object_get_class = [](Il2CppObject*) { return Id<Il2CppClass>(3); };
    api.il2cpp_class_is_assignable_from = [](Il2CppClass*, Il2CppClass*) { return true; };
    api.il2cpp_gchandle_get_target = [](Il2CppGCHandle handle) { return static_cast<Il2CppObject*>(handle); };
    api.il2cpp_gchandle_free = [](Il2CppGCHandle) { ++released; };
    api.il2cpp_field_get_value = [](Il2CppObject*, FieldInfo*, void* out) { *static_cast<Il2CppObject**>(out) = Id<Il2CppObject>(2); };
    api.il2cpp_string_new = [](const char* value) { pending.assign(value, value + std::strlen(value)); return Id<Il2CppObject>(7); };
    api.il2cpp_string_length = [](Il2CppObject*) { return static_cast<std::int32_t>(current.size()); };
    api.il2cpp_string_chars = [](Il2CppObject*) { return current.data(); };
    CabbirdIl2CppServiceV1 service{sizeof(service), 1, nullptr, WithRuntime, ReleaseHandles};
    Bind(&service);
    // Simulate a metadata-validated binding; no profile, hook or native address is supplied.
    g_state.binding.view = Id<Il2CppClass>(1); g_state.binding.manager = Id<Il2CppClass>(3);
    g_state.binding.alive = Id<MethodInfo>(1); g_state.binding.identity = Id<MethodInfo>(2);
    g_state.binding.refresh = Id<MethodInfo>(3); g_state.identity = "987654321";
    Target target; target.view = Id<void>(1); target.text = Id<void>(2);
    target.get = Id<MethodInfo>(4); target.set = Id<MethodInfo>(5);
    target.original = "UID: 987654321"; target.prefix = "UID: ";
    g_state.targets.push_back(std::move(target));
    Settings settings; settings.enabled = true; std::string error;
    strcpy_s(settings.display_uid, "12345678");
    Check(Configure(settings, error), "valid display accepted");
    Tick(&service); Check(current == u"UID: 12345678", "display applies without native profile or hook");
    Check(std::string(Snapshot().original_uid) == "987654321", "account identity remains original");
    const auto stable_writes = writes; Tick(&service); Check(writes == stable_writes, "unchanged display avoids repeated setter");
    current = u"UID: 987654321"; Tick(&service); Check(current == u"UID: 12345678", "game refresh is reapplied by existing update");
    settings.hide_prefix = true; Check(Configure(settings, error), "prefix setting accepted"); Tick(&service);
    Check(current == u"12345678", "hide prefix applies");
    settings.enabled = false; Check(Configure(settings, error), "restore request accepted"); Tick(&service);
    Check(current == u"UID: 987654321", "disable restores native watermark");
    settings.enabled = true; Check(Configure(settings, error), "reenable accepted"); Tick(&service);
    Check(cabbird::sdk::Succeeded(RestoreForStop()), "Game stop cleanup succeeds");
    Check(current == u"UID: 987654321", "stop restores native watermark");
    strcpy_s(settings.display_uid, "<b>123</b>"); Check(!Configure(settings, error), "markup rejected");
    strcpy_s(settings.display_uid, "123\n456"); Check(!Configure(settings, error), "multiline rejected");
    settings.display_uid[0] = 0; Check(!Configure(settings, error), "empty input rejected");
    Check(Shutdown(&service) && released == 2, "stop releases both managed roots");
    std::cout << "PASSED=" << passed << '\n';
}

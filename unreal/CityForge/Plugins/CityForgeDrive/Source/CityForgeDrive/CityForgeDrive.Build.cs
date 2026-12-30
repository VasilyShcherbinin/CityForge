using UnrealBuildTool;

public class CityForgeDrive : ModuleRules
{
    public CityForgeDrive(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new[] { "Core", "CoreUObject", "Engine", "InputCore" });
        RuntimeDependencies.Add("$(ProjectDir)/Content/CityForge/Drive/ground.bin", StagedFileType.UFS);
    }
}

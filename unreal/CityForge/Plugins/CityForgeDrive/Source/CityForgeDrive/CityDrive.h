#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "GameFramework/Pawn.h"
#include "CityDrive.generated.h"

UCLASS()
class ACityDriveMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    ACityDriveMode();
};

UCLASS()
class ACityDrivePawn : public APawn
{
    GENERATED_BODY()
public:
    ACityDrivePawn();
    void BeginPlay() override;
    void EndPlay(const EEndPlayReason::Type Reason) override;
    void Tick(float DeltaSeconds) override;
    void CalcCamera(float DeltaTime, FMinimalViewInfo& Out) override;

    float Speed = 0;
    bool bHelp = true;
    bool bBraking = false;
    bool bReady = false;
    float StopWarning = 0;

private:
    TArray<uint8> Grid;
    TArray<float> Terrain;
    FVector2D Centre = FVector2D::ZeroVector;
    double Heading = 0;
    double FollowYaw = 0;
    double RollAngle = 0;
    float Steer = 0;
    float Lean = 0;
    int32 CameraIndex = 0;
    bool bTest = false;
    float TestTime = 0;
    int32 TestPhase = 0;
    bool bPassed = true;
    bool bLookBack = false;
    float EngineRpm = 850;
    float Thrust = 0;
    float RoadNoise = 0;
    double Phase = 0;
    FRandomStream EngineNoise{442960};
    TMap<FString,FString> RenderingDefaults;
    UPROPERTY() TObjectPtr<class USoundWaveProcedural> Motor;
    UPROPERTY() TArray<TObjectPtr<USceneComponent>> Hubs;
    UPROPERTY() TArray<TObjectPtr<class UPointLightComponent>> BrakeLights;

    void RestartDrive();
    void Step(double Dt, float Pedal, float Turn, bool Brake);
    void Pose();
    void Sound(float Throttle);
    uint8 Surface(FVector2D P) const;
    double Height(FVector2D P) const;
    bool Blocked(FVector2D P, double Angle) const;
    void CheckDrive(APlayerController* PC, float Dt);
};

UCLASS()
class ACityDriveHUD : public AHUD
{
    GENERATED_BODY()
public:
    void DrawHUD() override;
};

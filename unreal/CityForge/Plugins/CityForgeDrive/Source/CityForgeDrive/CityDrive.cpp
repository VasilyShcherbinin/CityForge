#include "CityDrive.h"

#include "Camera/CameraTypes.h"
#include "Components/AudioComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "InputKeyEventArgs.h"
#include "HAL/IConsoleManager.h"
#include "Materials/MaterialInterface.h"
#include "Misc/FileHelper.h"
#include "Sound/SoundWaveProcedural.h"
#include "UnrealClient.h"

namespace
{
constexpr int32 Width = 6880;
constexpr int32 HeightRows = 4120;
constexpr int32 Cells = Width * HeightRows;
constexpr int32 ElevationCount = 431 * 259;
const FVector2D Start(-472.0, -175.05);  // UE axes in metres
constexpr double InitialYaw = 1.30;
FVector2D Forward(double Degrees)
{
    const double R = FMath::DegreesToRadians(Degrees);
    return FVector2D(FMath::Cos(R), FMath::Sin(R));
}
}

ACityDriveMode::ACityDriveMode()
{
    DefaultPawnClass = ACityDrivePawn::StaticClass();
    HUDClass = ACityDriveHUD::StaticClass();
}

ACityDrivePawn::ACityDrivePawn()
{
    PrimaryActorTick.bCanEverTick = true;
    RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Chassis"));
    bUseControllerRotationYaw = false;
    bUseControllerRotationPitch = false;
}

void ACityDrivePawn::BeginPlay()
{
    Super::BeginPlay();
    // Limit the non-Nanite district meshes to street-scale shadow clipmaps.
    // A cached-lighting offset of 8 EV covers the city's fixed 12.65 EV daylight.
    auto SetDriveCVar = [this](const TCHAR* Name, const TCHAR* Value)
    {
        if (auto* CVar = IConsoleManager::Get().FindConsoleVariable(Name))
        {
            RenderingDefaults.Add(Name,CVar->GetString());
            CVar->SetWithCurrentPriority(Value);
        }
    };
    SetDriveCVar(TEXT("r.EyeAdaptation.CachedLightingPreExposure"), TEXT("8"));
    SetDriveCVar(TEXT("r.Shadow.Virtual.Clipmap.FirstLevel"), TEXT("13"));
    SetDriveCVar(TEXT("r.Shadow.Virtual.Clipmap.LastLevel"), TEXT("14"));
    SetDriveCVar(TEXT("r.Shadow.Virtual.NormalBias"), TEXT("1.25"));
    // SouthamptonMap enables hardware ray tracing. Leave larger pools alone.
    const TCHAR* Pool = TEXT("r.RayTracing.ResidentGeometryMemoryPoolSizeInMB");
    if (auto* Size = IConsoleManager::Get().FindConsoleVariable(Pool))
        if (Size->GetInt() < 1536) SetDriveCVar(Pool,TEXT("1536"));
    // Read the revised collision mask only for the survey maps. Keep existing levels unchanged.
    const FString MapDir = FPaths::GetPath(GetWorld()->GetOutermost()->GetName());
    const bool bSurvey = MapDir.StartsWith(TEXT("/Game/CityForge/Survey"));
    const FString File = FPaths::ProjectContentDir() /
        (bSurvey ? MapDir.RightChop(6) : FString(TEXT("CityForge/Drive"))) / TEXT("ground.bin");
    if (!FFileHelper::LoadFileToArray(Grid, *File) || Grid.Num() != Cells + ElevationCount * sizeof(float))
    {
        UE_LOG(LogTemp, Error, TEXT("Drive: bad or missing ground.bin: %s"), *File);
        return;
    }
    Terrain.SetNumUninitialized(ElevationCount);
    FMemory::Memcpy(Terrain.GetData(), Grid.GetData() + Cells, ElevationCount * sizeof(float));
    Grid.SetNum(Cells, EAllowShrinking::No);

    int32 Parts = 0;
    auto AttachPart = [&](USceneComponent* Parent, const FString& Group, const FString& Finish)
    {
        const FString MeshPath = TEXT("/Game/CityForge/Drive/Meshes/SM_Drive_") + Group + TEXT("_") + Finish;
        const FString MatPath = TEXT("/Game/CityForge/StreetAssets/Materials/M_CF_") + Finish;
        auto* Mesh = LoadObject<UStaticMesh>(nullptr, *MeshPath);
        auto* Material = LoadObject<UMaterialInterface>(nullptr, *MatPath);
        if (!Mesh || !Material)
        {
            UE_LOG(LogTemp, Error, TEXT("Drive: missing asset for %s"), *MeshPath);
            return;
        }
        auto* Part = NewObject<UStaticMeshComponent>(this);
        Part->SetupAttachment(Parent);
        Part->SetMobility(EComponentMobility::Movable);
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Part->SetStaticMesh(Mesh);
        Part->SetMaterial(0, Material);
        Part->RegisterComponent();
        ++Parts;
    };
    for (const TCHAR* Finish : {TEXT("body"), TEXT("window"), TEXT("light"), TEXT("metal"), TEXT("rubber")})
        AttachPart(RootComponent, TEXT("Chassis"), Finish);
    for (const TCHAR* Wheel : {TEXT("FL"), TEXT("FR"), TEXT("RL"), TEXT("RR")})
    {
        auto* Hub = NewObject<USceneComponent>(this);
        Hub->SetupAttachment(RootComponent);
        Hub->SetRelativeLocation(FVector(Wheel[0]=='F' ? 128 : -128, Wheel[1]=='L' ? -75.6 : 75.6, 30.6));
        Hub->RegisterComponent();
        Hubs.Add(Hub);
        AttachPart(Hub, Wheel, TEXT("metal"));
        AttachPart(Hub, Wheel, TEXT("rubber"));
    }
    for (int Sign : {-1, 1})
    {
        auto* Light = NewObject<UPointLightComponent>(this);
        Light->SetupAttachment(RootComponent);
        Light->SetRelativeLocation(FVector(-214, Sign * 56, 82));
        Light->SetLightColor(FLinearColor(1, .008f, .002f));
        Light->SetCastShadows(false);
        Light->SetAttenuationRadius(105);
        Light->SetIntensity(0);
        Light->RegisterComponent();
        BrakeLights.Add(Light);
    }
    bReady = Parts == 13 && !Blocked(Start, InitialYaw);
    bTest = FParse::Param(FCommandLine::Get(), TEXT("CFDriveCheck"));
    if (bTest && bSurvey)
    {
        // Sweep the full car footprint across the link in both lanes of Harbour Parade.
        bool bClear = true;
        const FVector2D Road(0.265, 0.964);
        for (int StepIndex = -24; StepIndex <= 24; ++StepIndex)
        {
            const FVector2D P = FVector2D(-1232.91, -781.891) + Road * (StepIndex * .25);
            for (double Lane : {-1.25, 1.25})
                bClear &= !Blocked(P + FVector2D(-Road.Y, Road.X) * Lane, 74.63);
        }
        bPassed &= bClear;
        UE_LOG(LogTemp, Display, TEXT("CityForge Harbour Parade clearance=%d"), bClear);
    }
    RestartDrive();
    if (bReady && GetWorld()->AllowAudioPlayback())
    {
        Motor = NewObject<USoundWaveProcedural>(this);
        Motor->SetSampleRate(24000);
        Motor->NumChannels = 1;
        Motor->Duration = INDEFINITELY_LOOPING_DURATION;
        Motor->bLooping = false;
        Sound(0);
        auto* EngineAudio = NewObject<UAudioComponent>(this);
        EngineAudio->bAutoActivate = false;
        EngineAudio->SetupAttachment(RootComponent);
        EngineAudio->RegisterComponent();
        EngineAudio->SetSound(Motor);
        EngineAudio->Play();
    }
    UE_LOG(LogTemp, Display, TEXT("CityForge Drive ready=%d meshes=%d pose=%s"), bReady, Parts, *GetActorLocation().ToString());
}

void ACityDrivePawn::EndPlay(const EEndPlayReason::Type Reason)
{
    for (const auto& Entry : RenderingDefaults)
        if (auto* CVar = IConsoleManager::Get().FindConsoleVariable(*Entry.Key))
            CVar->SetWithCurrentPriority(*Entry.Value);
    Super::EndPlay(Reason);
}

void ACityDrivePawn::Sound(float Throttle)
{
    // Four-cylinder firing impulses, with filtered tyre noise and simulated changes of gear.
    if (!Motor) return;
    const int Count = 3600 - Motor->GetAvailableAudioByteCount()/2;
    if (Count < 256) return;
    TArray<int16, TInlineAllocator<3600>> Buffer;
    Buffer.SetNumUninitialized(Count);
    const float V = FMath::Abs(Speed);
    const float Ratio = V<10 ? 425 : V<17 ? 266 : V<25 ? 190 : 142;
    const float Rpm = 840 + V*Ratio + FMath::Abs(Throttle)*360;
    const float Load = bBraking ? 0 : FMath::Abs(Throttle);
    for (int16& Sample : Buffer)
    {
        EngineRpm += (Rpm-EngineRpm)*.00038f;
        Thrust += (Load-Thrust)*.00085f;
        Phase = FMath::Fmod(Phase + EngineRpm/(30.*24000.),1.);
        const float Cycle = float(Phase)*2.f*PI;
        const float Noise = EngineNoise.FRand()*2-1;
        RoadNoise += (Noise-RoadNoise)*.19f;
        const float Combustion = FMath::Sin(Cycle)+.56f*FMath::Sin(2*Cycle+.45f)
            + .24f*FMath::Sin(3*Cycle) + .12f*FMath::Sin(6*Cycle+.8f);
        Sample = int16((1150 + 1650*Thrust)*Combustion + (110+V*64)*RoadNoise);
    }
    Motor->QueueAudio(reinterpret_cast<const uint8*>(Buffer.GetData()),Count*2);
}

uint8 ACityDrivePawn::Surface(FVector2D P) const
{
    const int32 X = FMath::FloorToInt((P.X + 2240) * 2);
    const int32 Y = FMath::FloorToInt((P.Y + 1600) * 2);
    if (X < 0 || X >= Width || Y < 0 || Y >= HeightRows) return 1;
    return Grid[Y*Width + X];
}

double ACityDrivePawn::Height(FVector2D P) const
{
    // Same NW-SE triangle split as the v2 Terrain class.
    const double X = FMath::Clamp((P.X + 2240) / 8, 0., 430.);
    const double Y = FMath::Clamp((P.Y + 1600) / 8, 0., 257.5);
    const int32 I = FMath::Min(429, int32(X)), J = int32(Y);
    const double U = X - I, V = Y - J;
    const float* Z = Terrain.GetData() + 431*J + I;
    const uint8 S = Surface(P);
    const double Lift = S == 2 ? .05 : (S == 3 ? .015 : .018);
    return Lift + (1-FMath::Max(U,V))*Z[0] + FMath::Min(U,V)*Z[432]
        + FMath::Max(0., U-V)*Z[1] + FMath::Max(0., V-U)*Z[431];
}

bool ACityDrivePawn::Blocked(FVector2D P, double Angle) const
{
    const FVector2D F = Forward(Angle), R(-F.Y, F.X);
    for (int X = -5; X <= 5; ++X)
        for (int Y = -2; Y <= 2; ++Y)
            if (Surface(P + F*(.39*X) + R*(.435*Y)) == 1) return true;
    return false;
}

void ACityDrivePawn::RestartDrive()
{
    Centre = Start;
    Heading = FollowYaw = InitialYaw;
    Steer = Speed = Lean = StopWarning = 0;
    RollAngle = 0;
    CameraIndex = 0;
    Pose();
}

void ACityDrivePawn::Step(double Dt, float Pedal, float Turn, bool Brake)
{
    // Kinematic bicycle model, metric units, speed-sensitive steering.
    const float V = FMath::Abs(Speed);
    const float MaxAngle = 32.f / (1.f + .012f * V * V);
    Steer = FMath::FInterpConstantTo(Steer, Turn*MaxAngle, float(Dt), Turn == 0 ? 122.f : 91.f);
    const bool Opposing = Pedal * Speed < 0;
    bBraking = Brake || Opposing;
    if (bBraking || Pedal == 0)
    {
        const float Decel = Brake ? 12.f : (Opposing ? 8.9f : .94f + .004f*V*V);
        Speed = FMath::FInterpConstantTo(Speed, 0.f, float(Dt), Decel);
    }
    else
    {
        const float Power = Pedal > 0 ? 5.8f : 3.45f;
        Speed = FMath::Clamp(Speed + float(Dt) * (Power * Pedal - .0049f*Speed*V), -8.f, 32.f);
    }
    if (Surface(Centre) == 0 && FMath::Abs(Speed) > 8)
        Speed = FMath::FInterpConstantTo(Speed, 0.f, float(Dt), 11.f);

    const double Distance = Speed * Dt;
    const double Beta = FMath::Atan(.5 * FMath::Tan(FMath::DegreesToRadians(double(Steer))));
    const double YawDelta = FMath::RadiansToDegrees(Distance * FMath::Sin(Beta) / 1.28);
    const FVector2D Next = Centre + Forward(Heading + .5*YawDelta + FMath::RadiansToDegrees(Beta))*Distance;
    if (Blocked(Next, Heading + YawDelta))
    {
        Speed = 0;
        StopWarning = .65f;
        return;
    }
    Centre = Next;
    Heading = FRotator::NormalizeAxis(Heading + YawDelta);
    RollAngle = FRotator::NormalizeAxis(RollAngle - FMath::RadiansToDegrees(Distance / .306));
}

void ACityDrivePawn::Pose()
{
    const FVector2D F = Forward(Heading), R(-F.Y, F.X);
    const double Front = Height(Centre + F*1.28), Rear = Height(Centre - F*1.28);
    const double Left = Height(Centre - R*.756), Right = Height(Centre + R*.756);
    const double Pitch = FMath::RadiansToDegrees(FMath::Atan2(Front-Rear,2.56));
    const double Bank = FMath::RadiansToDegrees(FMath::Atan2(Left-Right,1.512));
    SetActorLocationAndRotation(FVector(Centre.X*100, Centre.Y*100, (Front+Rear+Left+Right)*25 + .7),
        FRotator(Pitch, Heading, Bank+Lean));
    for (int I=0; I<Hubs.Num(); ++I)
        Hubs[I]->SetRelativeRotation(FRotator(RollAngle, I < 2 ? Steer : 0, 0));
    for (UPointLightComponent* Light : BrakeLights)
        Light->SetIntensity(bBraking ? 2600.f : 0.f);
}

void ACityDrivePawn::Tick(float Dt)
{
    Super::Tick(Dt);
    auto* PC = Cast<APlayerController>(GetController());
    if (!PC || !bReady) return;
    if (bTest) CheckDrive(PC, Dt);
    auto Down = [PC](const FKey& Key) { return PC->IsInputKeyDown(Key); };
    if (!bTest && GetWorld()->WorldType==EWorldType::Game && PC->WasInputKeyJustPressed(EKeys::Escape))
        FPlatformMisc::RequestExit(false);
    bLookBack = Down(EKeys::Q);
    if (PC->WasInputKeyJustPressed(EKeys::R)) RestartDrive();
    if (PC->WasInputKeyJustPressed(EKeys::C)) CameraIndex = (CameraIndex+1)%3;
    if (PC->WasInputKeyJustPressed(EKeys::H)) bHelp = !bHelp;
    const float Throttle = float(Down(EKeys::W) || Down(EKeys::Up)) - float(Down(EKeys::S) || Down(EKeys::Down));
    const float Turn = float(Down(EKeys::D) || Down(EKeys::Right)) - float(Down(EKeys::A) || Down(EKeys::Left));
    StopWarning = FMath::Max(0.f,StopWarning-Dt);
    const double Frame = FMath::Min(double(Dt), .1);
    const int Steps = FMath::Max(1, FMath::CeilToInt(Frame*160));
    for (int I=0; I<Steps; ++I)
        Step(Frame/Steps,Throttle,Turn,Down(EKeys::SpaceBar));
    Lean = FMath::FInterpTo(Lean, FMath::Clamp(-Steer*Speed*Speed*.001f,-2.f,2.f),Dt,7.f);
    FollowYaw += FRotator::NormalizeAxis(Heading-FollowYaw) * (1-FMath::Exp(-7.0*Frame));
    Pose();
    Sound(Throttle);
}

void ACityDrivePawn::CalcCamera(float Dt, FMinimalViewInfo& Out)
{
    if (!bReady) { Super::CalcCamera(Dt,Out); return; }
    const FVector P = GetActorLocation();
    if (CameraIndex == 2 && !bLookBack)
    {
        Out.Location = GetActorTransform().TransformPosition(FVector(209,0,112));
        Out.Rotation = FRotator(GetActorRotation().Pitch-3,Heading,0);
        Out.FOV = 88;
        return;
    }
    const bool Wide = CameraIndex == 1;
    const FVector2D F = Forward(FollowYaw + (bLookBack ? 180 : 0));
    double Arm = Wide ? 8.7 : 5.8;
    for (double D=2; D<=Arm; D+=.22)
        if (Surface(Centre-F*D)==1) { Arm = D-.35; break; }
    Out.Location = P + FVector(-F.X*Arm*100,-F.Y*Arm*100,(Wide ? 475 : 277)-Arm*GetActorRotation().Pitch*1.2);
    Out.Rotation = (P + FVector(F.X*310,F.Y*310,92) - Out.Location).Rotation();
    Out.FOV = (Wide ? 78.f : 74.f) + FMath::Abs(Speed)*.19f;
}

void ACityDriveHUD::DrawHUD()
{
    Super::DrawHUD();
    const auto* Car = Cast<ACityDrivePawn>(PlayerOwner->GetPawn());
    if (!Canvas || !Car || (!Car->bHelp && Car->bReady)) return;
    const float Scale = FMath::Clamp(Canvas->SizeX/1600.f,.7f,1.6f);
    const float Y = Canvas->SizeY-98*Scale;
    const FLinearColor Ink(.009f,.017f,.026f,.87f), Mint(.18f,.93f,.76f), White = FLinearColor::White;
    DrawRect(Ink,28*Scale,Y,189*Scale,70*Scale);
    DrawRect(Mint,28*Scale,Y,4*Scale,70*Scale);
    const int Mph = FMath::RoundToInt(FMath::Abs(Car->Speed)*2.23694f);
    DrawText(FString::Printf(TEXT("%02d"),Mph), White,47*Scale,Y+7*Scale,GEngine->GetLargeFont(),2.1f*Scale);
    DrawText(TEXT("MPH"), Mint,114*Scale,Y+29*Scale,GEngine->GetMediumFont(),Scale);
    DrawText(Car->Speed<0 ? TEXT("R") : TEXT("D"),White,174*Scale,Y+18*Scale,GEngine->GetLargeFont(),1.25f*Scale);
    if (Canvas->SizeX>780)
    {
        const FString Hint=TEXT("W / S   Drive / Reverse     A / D   Steer     Space   Brake     C   Camera     Q   Look back     R   Reset     H   Hide");
        float W=0,H=0;
        GetTextSize(Hint,W,H,GEngine->GetMediumFont(),Scale);
        const float X = Canvas->SizeX - W - 42*Scale;
        DrawRect(Ink,X-14*Scale,Y+27*Scale,W+28*Scale,43*Scale);
        DrawText(Hint,White,X,Y+48*Scale-H*.5f,GEngine->GetMediumFont(),Scale);
    }
    if (!Car->bReady || Car->StopWarning>0)
        DrawText(Car->bReady ? TEXT("Blocked   /   Back up or press R") : TEXT("Drive assets missing"),
            White,35*Scale,Y-40*Scale,GEngine->GetMediumFont(),1.1f*Scale);
}

void ACityDrivePawn::CheckDrive(APlayerController* PC, float Dt)
{
#if !UE_BUILD_SHIPPING
    TestTime += FMath::Min(Dt, .1f);
    auto Key = [PC](FKey K, bool Press)
    {
        PC->InputKey(FInputKeyEventArgs(nullptr, FInputDeviceId::CreateFromInternalId(0), K,
            Press ? IE_Pressed : IE_Released, Press ? 1.f : 0.f, false, FPlatformTime::Cycles64()));
    };
    auto Check = [&](bool Valid)
    {
        bPassed &= Valid;
        UE_LOG(LogTemp, Display, TEXT("Drive test %d OK=%d X=%.2f Y=%.2f speed=%.2f yaw=%.2f camera=%d"),
            TestPhase,Valid,Centre.X,Centre.Y,Speed,Heading,CameraIndex);
        ++TestPhase;
    };
    auto Capture = [](const TCHAR* Name)
    {
        FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/TEXT("Screenshots")/Name,true,false);
    };
    if (TestPhase==0 && TestTime>3)
    {
        Capture(TEXT("DriveStart.png"));
        Key(EKeys::W,true); Check(Speed==0 && !Blocked(Start,InitialYaw));
    }
    else if (TestPhase==1 && TestTime>7)
    {
        Capture(TEXT("DriveMotion.png"));
        Key(EKeys::W,false); Key(EKeys::SpaceBar,true);
        Check(Speed>14 && Centre.X>-440 && StopWarning<=0);
    }
    else if (TestPhase==2 && TestTime>9.2f)
    {
        Key(EKeys::SpaceBar,false); Key(EKeys::S,true); Key(EKeys::D,true);
        Check(FMath::Abs(Speed)<.1);
    }
    else if (TestPhase==3 && TestTime>10.35f)
    {
        Key(EKeys::S,false); Key(EKeys::D,false); Key(EKeys::C,true);
        Check(Speed < -2 && Heading < -2);
    }
    else if (TestPhase==4 && TestTime>10.65f)
    {
        Key(EKeys::C,false); Capture(TEXT("DriveTurn.png"));
        Check(CameraIndex==1);
    }
    else if (TestPhase==5 && TestTime>11.3f)
    {
        Key(EKeys::R,true); Check(true);
    }
    else if (TestPhase==6 && TestTime>11.6f)
    {
        Key(EKeys::R,false); Check(Centre.Equals(Start,.001) && Speed==0 && CameraIndex==0);
        Key(EKeys::W,true);
        Key(EKeys::A,true);
    }
    else if (TestPhase==7 && TestTime>12.65f)
    {
        Key(EKeys::A,false); Check(Heading < -10);
    }
    else if (TestPhase==8 && TestTime>16)
    {
        Key(EKeys::W,false); Check(StopWarning>0 && Speed==0);
        Key(EKeys::R,true);
    }
    else if (TestPhase==9 && TestTime>16.3f)
    {
        Key(EKeys::R,false); Key(EKeys::C,true); Check(CameraIndex==0);
    }
    else if (TestPhase==10 && TestTime>16.6f)
    {
        Key(EKeys::C,false); Check(CameraIndex==1);
    }
    else if (TestPhase==11 && TestTime>16.9f)
    {
        Key(EKeys::C,true); Check(true);
    }
    else if (TestPhase==12 && TestTime>17.5f)
    {
        Key(EKeys::C,false); Capture(TEXT("DriveFront.png")); Check(CameraIndex==2);
    }
    else if (TestPhase==13 && TestTime>18)
    {
        Key(EKeys::Q,true); Check(true);
    }
    else if (TestPhase==14 && TestTime>18.7f)
    {
        Capture(TEXT("DriveRear.png")); Check(bLookBack);
        Key(EKeys::Q,false);
    }
    else if (TestPhase==15 && TestTime>19.4f)
    {
        Check(!bLookBack);
        UE_LOG(LogTemp, Display, TEXT("CityForge Drive checks passed=%d"),bPassed);
        FPlatformMisc::RequestExit(false);
    }
#endif
}

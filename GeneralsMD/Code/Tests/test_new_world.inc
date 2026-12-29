// NewWorld's engine changes: unit modifiers and tiers of upgrades, the salvage limit and the New World
// campaigns.  Included by test_gameengine.cpp.

#include "Common/GlobalData.h"
#include "Common/ThingFactory.h"
#include "Common/ThingTemplate.h"
#include "Common/Upgrade.h"
#include "GameClient/CampaignManager.h"

/// the stores an upgrade's names are looked up in, empty; the test process's own back when it goes
class NewWorldStores
{
public:
	NewWorldStores()
	{
		bootOnce();
		m_savedThings = TheThingFactory;
		m_savedUpgrades = TheUpgradeCenter;
		m_savedData = TheWritableGlobalData;
		TheWritableGlobalData = NEW GlobalData;
		TheThingFactory = NEW ThingFactory;
		TheUpgradeCenter = NEW UpgradeCenter;
	}
	~NewWorldStores()
	{
		delete TheUpgradeCenter;
		delete TheThingFactory;
		TheUpgradeCenter = m_savedUpgrades;
		TheThingFactory = m_savedThings;
		delete TheWritableGlobalData;
		TheWritableGlobalData = m_savedData;
		remove( TEST_INI );
	}
	/// FALSE when the parser refused it
	Bool read( const char *text )
	{
		writeFile( TEST_INI, text );
		try
		{
			INI ini;
			ini.load( AsciiString( TEST_INI ), INI_LOAD_OVERWRITE, NULL );
		}
		catch( ... )
		{
			return FALSE;
		}
		TheUpgradeCenter->resolveLinks();
		return TRUE;
	}

private:
	ThingFactory *m_savedThings;
	UpgradeCenter *m_savedUpgrades;
	GlobalData *m_savedData;
};

static Int newWorldChange( const ThingTemplate *thing, const UpgradeMaskType &owned, UnitModifierField field )
{
	UnitModifier modifier;
	TheUpgradeCenter->findUnitModifier( thing, owned, NULL, &modifier );
	return modifier.m_change[ field ];
}

TEST( new_world_a_changed_price_goes_up_to_the_next_five )
{
	CHECK_EQ( UnitModifier_applyToCost( 900, 900 ), 985 );
	CHECK_EQ( UnitModifier_applyToCost( 700, 300 ), 725 );
	CHECK_EQ( UnitModifier_applyToCost( 1200, -1000 ), 1080 );
	CHECK_EQ( UnitModifier_applyToCost( 901, 0 ), 901 );		// nothing changes it: not rounded either
	CHECK_EQ( UnitModifier_applyToCost( 0, 900 ), 0 );
	CHECK_EQ( UnitModifier_applyUp( 4, 2500 ), 5 );
	CHECK_EQ( UnitModifier_applyUp( 1, 2500 ), 2 );
}

TEST( new_world_of_a_groups_tiers_the_highest_owned_counts )
{
	NewWorldStores stores;
	const ThingTemplate *tank = TheThingFactory->newTemplate( "NwProbeTankA" );
	const ThingTemplate *other = TheThingFactory->newTemplate( "NwOtherTank" );
	CHECK( stores.read(
		"Upgrade NwProbe_L1\n  UnitModifier = Targets:NwProbeTank* Cost:5% Health:10%\n  ModifierGroup = Armor\n  ModifierLevel = 1\nEnd\n"
		"Upgrade NwProbe_L2\n  UnitModifier = Targets:NwProbeTankA, NwNobody Cost:10% Health:15% Speed:-9%\n  ModifierGroup = Armor\n  ModifierLevel = 2\n"
		"  RequiresUpgrade = NwProbe_L1\nEnd\n"
		"Upgrade NwProbe_Gun\n  UnitModifier = Targets:NwProbeTankA Cost:9% RateOfFire:-2.5%\nEnd\n" ) );
	const UpgradeTemplate *first = TheUpgradeCenter->findUpgrade( "NwProbe_L1" ), *second = TheUpgradeCenter->findUpgrade( "NwProbe_L2" );
	const UpgradeTemplate *gun = TheUpgradeCenter->findUpgrade( "NwProbe_Gun" );
	CHECK( first != NULL && second != NULL && gun != NULL );
	CHECK( second->getRequiredUpgrade() == first && first->getRequiredUpgrade() == NULL );

	UpgradeMaskType owned = first->getUpgradeMask();
	CHECK_EQ( newWorldChange( tank, owned, UNITMOD_COST ), 500 );
	CHECK_EQ( newWorldChange( tank, owned, UNITMOD_HEALTH ), 1000 );
	CHECK_EQ( newWorldChange( other, owned, UNITMOD_COST ), 0 );
	owned.set( second->getUpgradeMask() );
	CHECK_EQ( newWorldChange( tank, owned, UNITMOD_HEALTH ), 1500 );
	CHECK_EQ( newWorldChange( tank, owned, UNITMOD_SPEED ), -900 );
	owned.set( gun->getUpgradeMask() );
	CHECK_EQ( newWorldChange( tank, owned, UNITMOD_COST ), 1900 );
	CHECK_EQ( newWorldChange( tank, owned, UNITMOD_RATE_OF_FIRE ), -250 );
}

TEST( new_world_a_unit_modifier_line_that_says_nothing_known_is_refused )
{
	static const char *const LINES[] = { "Targets:A Haste:9%", "Targets:A Speed:x%", "Targets:A Speed:-95%", "Speed:9%%", "Alone" };
	for( const char *line : LINES )
	{
		NewWorldStores stores;
		const std::string text = std::string( "Upgrade NwProbe_Bad\n  UnitModifier = " ) + line + "\nEnd\n";
		CHECK( !stores.read( text.c_str() ) );
	}
}

TEST( new_world_salvage_is_limited_only_where_the_data_sells_its_steps )
{
	NewWorldStores stores;
	CHECK_EQ( TheUpgradeCenter->getSalvageLimit( NULL ), 3 );
	CHECK( stores.read( "Upgrade NwProbe_Salvage\n  SalvageLevel = 1\nEnd\n" ) );
	CHECK_EQ( TheUpgradeCenter->getSalvageLimit( NULL ), 0 );
}

TEST( new_world_an_upgrade_priced_in_research_points_costs_no_money )
{
	NewWorldStores stores;
	CHECK( !TheUpgradeCenter->usesResearchPoints() );
	CHECK( stores.read( "Upgrade NwProbe_Science\n  BuildCost = 2000\n  ResearchCost = 150\nEnd\n" ) );
	const UpgradeTemplate *science = TheUpgradeCenter->findUpgrade( "NwProbe_Science" );
	CHECK( science != NULL );
	CHECK_EQ( science->calcCostToBuild( NULL ), 0 );
	CHECK_EQ( science->getResearchCost(), 150 );
	CHECK( TheUpgradeCenter->usesResearchPoints() );
}

TEST( new_world_a_region_wears_the_side_its_campaign_names )
{
	CHECK( bootOnce() );
	CampaignManager manager;
	Campaign *region = manager.newCampaign( "NW_Region1" ), *retail = manager.newCampaign( "GEN_GLA" );
	region->m_playerFactionName = "USA";
	CHECK( region->isNewWorld() );
	CHECK( !retail->isNewWorld() );
	CHECK_STR( region->getPictureSide().str(), "USA" );
	CHECK_STR( retail->getPictureSide().str(), "gla" );
	CHECK_EQ( region->getMod(), -1 );
	CHECK_STR( CampaignManager::trackOf( region->m_name ).str(), "nw_region1" );		// what its progress is kept under
}

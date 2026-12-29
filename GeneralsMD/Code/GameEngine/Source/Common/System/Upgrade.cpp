/*
**	Command & Conquer Generals Zero Hour(tm)
**	Copyright 2025 Electronic Arts Inc.
**
**	This program is free software: you can redistribute it and/or modify
**	it under the terms of the GNU General Public License as published by
**	the Free Software Foundation, either version 3 of the License, or
**	(at your option) any later version.
**
**	This program is distributed in the hope that it will be useful,
**	but WITHOUT ANY WARRANTY; without even the implied warranty of
**	MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
**	GNU General Public License for more details.
**
**	You should have received a copy of the GNU General Public License
**	along with this program.  If not, see <http://www.gnu.org/licenses/>.
*/
// Modified 2025-2026 by Olcay Seygan for Zero Hour Reforged; see the git history.

////////////////////////////////////////////////////////////////////////////////
//																																						//
//  (c) 2001-2003 Electronic Arts Inc.																				//
//																																						//
////////////////////////////////////////////////////////////////////////////////

// FILE: Upgrade.cpp //////////////////////////////////////////////////////////////////////////////
// Author: Colin Day, March 2002
// Desc:   Upgrade system for players
///////////////////////////////////////////////////////////////////////////////////////////////////

// USER INCLUDES //////////////////////////////////////////////////////////////////////////////////
#include "PreRTS.h"	// This must go first in EVERY cpp file int the GameEngine

#define DEFINE_VETERANCY_NAMES
#include "Platform/MSVCCompat.h"	// strncasecmp, taught to MSVC
#include "Common/Upgrade.h"
#include "Common/Player.h"
#include "Common/ThingFactory.h"
#include "Common/ThingTemplate.h"
#include "Common/Xfer.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/Object.h"
#include "GameClient/InGameUI.h"
#include "GameClient/Image.h"


const char *TheUpgradeTypeNames[] = 
{
	"PLAYER",
	"OBJECT",
	NULL
};

// PUBLIC /////////////////////////////////////////////////////////////////////////////////////////
class UpgradeCenter *TheUpgradeCenter = NULL;

///////////////////////////////////////////////////////////////////////////////////////////////////
// UPGRADE ////////////////////////////////////////////////////////////////////////////////////////
///////////////////////////////////////////////////////////////////////////////////////////////////

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
Upgrade::Upgrade( const UpgradeTemplate *upgradeTemplate )
{

	m_template = upgradeTemplate;
	m_status = UPGRADE_STATUS_INVALID;
	m_next = NULL;
	m_prev = NULL;

}  // end Upgrade

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
Upgrade::~Upgrade( void )
{

}  // end ~Upgrade

// ------------------------------------------------------------------------------------------------
/** CRC */
// ------------------------------------------------------------------------------------------------
void Upgrade::crc( Xfer *xfer )
{

}  // end crc

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void Upgrade::xfer( Xfer *xfer )
{

	// version
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );

	// status
	xfer->xferUser( &m_status, sizeof( UpgradeStatusType ) );

}  // end xfer

// ------------------------------------------------------------------------------------------------
/** Load post process */
// ------------------------------------------------------------------------------------------------
void Upgrade::loadPostProcess( void )
{

}  // end loadPostProcess

///////////////////////////////////////////////////////////////////////////////////////////////////
// UPGRADE TEMPLATE ///////////////////////////////////////////////////////////////////////////////
///////////////////////////////////////////////////////////////////////////////////////////////////

// A map's rules file can set these.  A time past an Int of frames was a float-to-int conversion the
// platforms answer differently (see ThingTemplate's BuildTimeRange), and a cost past an Int was
// sscanf's undefined overflow.  Both are refused, the same way on every machine.
static const INI::RealRange UpgradeBuildTimeRange = { 0.0f, 86400.0f };
static const INI::IntRange UpgradeBuildCostRange = { 0, 1000000 };
static const INI::IntRange ModifierLevelRange = { 0, 100 };		// NW
static const INI::IntRange SalvageLevelRange = { 0, 3 };			// NW

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
const FieldParse UpgradeTemplate::m_upgradeFieldParseTable[] =
{

	{ "DisplayName",				INI::parseAsciiString,		NULL, offsetof( UpgradeTemplate, m_displayNameLabel ) },
	{ "Type",								INI::parseIndexList,			TheUpgradeTypeNames, offsetof( UpgradeTemplate, m_type ) },
	{ "BuildTime",					INI::parseRealInRange,		&UpgradeBuildTimeRange, offsetof( UpgradeTemplate, m_buildTime ) },
	{ "BuildCost",					INI::parseIntInRange,			&UpgradeBuildCostRange, offsetof( UpgradeTemplate, m_cost ) },
	{ "ResearchCost",				INI::parseIntInRange,			&UpgradeBuildCostRange, offsetof( UpgradeTemplate, m_researchCost ) },		// NW
	{ "ButtonImage",				INI::parseAsciiString,		NULL, offsetof( UpgradeTemplate, m_buttonImageName ) },
	{ "ResearchSound",			INI::parseAudioEventRTS,	NULL, offsetof( UpgradeTemplate, m_researchSound ) }, 
	{ "UnitSpecificSound",	INI::parseAudioEventRTS,	NULL, offsetof( UpgradeTemplate, m_unitSpecificSound ) }, 
	{ "AcademyClassify",		INI::parseIndexList,			TheAcademyClassificationTypeNames, offsetof( UpgradeTemplate, m_academyClassificationType ) },
	// NW
	{ "UnitModifier",				UpgradeTemplate::parseUnitModifier,	NULL, 0 },
	{ "ModifierGroup",			INI::parseAsciiString,		NULL, offsetof( UpgradeTemplate, m_modifierGroup ) },
	{ "ModifierLevel",			INI::parseIntInRange,			&ModifierLevelRange, offsetof( UpgradeTemplate, m_modifierLevel ) },
	{ "RequiresUpgrade",		INI::parseAsciiString,		NULL, offsetof( UpgradeTemplate, m_requiredUpgradeName ) },
	{ "SalvageLevel",				INI::parseIntInRange,			&SalvageLevelRange, offsetof( UpgradeTemplate, m_salvageLevel ) },
	{ NULL,						NULL,												 NULL, 0 }  // keep this last

};

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
UpgradeTemplate::UpgradeTemplate( void )
{
	//Added By Sadullah Nader
	//Initialization(s) inserted
	m_cost = 0;
	m_researchCost = 0;
	//
	m_type = UPGRADE_TYPE_PLAYER;
	m_nameKey = NAMEKEY_INVALID;
	m_buildTime = 0.0f;
	m_next = NULL;
	m_prev = NULL;
	m_buttonImage = NULL;
	m_academyClassificationType = ACT_NONE;
	m_unitModifiersFromEarlierBlock = FALSE;
	m_modifierGroupID = -1;
	m_modifierLevel = 0;
	m_requiredUpgrade = NULL;
	m_salvageLevel = 0;

}  // end UpgradeTemplate

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
UpgradeTemplate::~UpgradeTemplate( void )
{

}  // end ~UpgradeTemplate

//-------------------------------------------------------------------------------------------------
/** Calculate the time it takes (in logic frames) for a player to build this UpgradeTemplate */
//-------------------------------------------------------------------------------------------------
Int UpgradeTemplate::calcTimeToBuild( Player *player ) const
{
	if( player->buildsInstantly() )
	{
		return 1;
	}

	///@todo modify this by power state of player
	const Real handicap = player->getHandicap()->getGenericHandicap( Handicap::BUILDTIME );
	if( handicap != 1.0f )
		return m_buildTime * LOGICFRAMES_PER_GAME_SECOND * handicap;
	return m_buildTime * LOGICFRAMES_PER_GAME_SECOND;

}  // end calcTimeToBuild

//-------------------------------------------------------------------------------------------------
/** Calculate the cost takes this player to build this upgrade */
//-------------------------------------------------------------------------------------------------
Int UpgradeTemplate::calcCostToBuild( Player *player ) const
{

	// NW: an upgrade priced in research points costs no money
	if( m_researchCost > 0 )
		return 0;

	///@todo modify this by any player handicaps
	return m_cost;

}  // end calcCostToBuild

//-------------------------------------------------------------------------------------------------
/** NW: "9%", "-9", "2.5%" in hundredths of a percent.  By hand and in whole numbers: a float parsed and
	* scaled could round to another hundredth on another machine. */
//-------------------------------------------------------------------------------------------------
static Int scanPercentHundredths( const char *text )
{
	const Bool negative = *text == '-';
	if( *text == '-' || *text == '+' )
		++text;
	if( *text < '0' || *text > '9' )
		throw INI_INVALID_DATA;
	Int value = 0;
	for( ; *text >= '0' && *text <= '9'; ++text )
	{
		value = value * 10 + ( *text - '0' );
		if( value > 1000 )
			throw INI_INVALID_DATA;
	}
	value *= 100;
	if( *text == '.' )
	{
		++text;
		for( Int place = 10; *text >= '0' && *text <= '9'; ++text, place /= 10 )
			value += ( *text - '0' ) * place;
	}
	if( *text == '%' )
		++text;
	if( *text != 0 )
		throw INI_INVALID_DATA;
	return negative ? -value : value;
}

static const Int UNITMOD_LEAST = -9000;		///< no field goes under a tenth of what it was, however many upgrades add up

//-------------------------------------------------------------------------------------------------
/** NW: UnitModifier = Targets:AmericaTankCrusader,AmericaVehicle* Cost:9% Speed:-9% Health:15%
	* Any number of lines; a field left out changes nothing.  A line without Targets is an object upgrade's
	* and means the object it is on. */
//-------------------------------------------------------------------------------------------------
/*static*/ void UpgradeTemplate::parseUnitModifier( INI *ini, void *instance, void * /*store*/, const void * /*userData*/ )
{
	static const char *const FIELD_NAMES[ UNITMOD_COUNT ] =
		{ "Cost", "BuildTime", "Speed", "Health", "Damage", "RateOfFire", "Range", "Clip", "Flares" };

	UpgradeTemplate *self = (UpgradeTemplate *)instance;
	if( self->m_unitModifiersFromEarlierBlock )
	{
		self->m_unitModifiers.clear();
		self->m_unitModifiersFromEarlierBlock = FALSE;
	}

	UnitModifierLine line;
	Bool inTargets = FALSE;		// "Targets:A, B" with a space after the comma is still the list
	for( const char *token = ini->getNextTokenOrNull(); token != NULL; token = ini->getNextTokenOrNull() )
	{
		const char *names = NULL;
		const char *colon = strchr( token, ':' );
		if( colon == NULL )
		{
			if( !inTargets )
				throw INI_INVALID_DATA;
			names = token;
		}
		else if( strncasecmp( token, "Targets:", 8 ) == 0 )
		{
			inTargets = TRUE;
			names = colon + 1;
		}
		if( names != NULL )
		{
			while( *names != 0 )
			{
				const char *end = names;
				while( *end != 0 && *end != ',' )
					++end;
				if( end != names )
				{
					const std::string name( names, end - names );
					line.m_targets.push_back( AsciiString( name.c_str() ) );
				}
				names = *end == ',' ? end + 1 : end;
			}
			continue;
		}

		inTargets = FALSE;
		Int field = 0;
		while( field < UNITMOD_COUNT && ( strlen( FIELD_NAMES[ field ] ) != (size_t)( colon - token ) ||
																			strncasecmp( token, FIELD_NAMES[ field ], colon - token ) != 0 ) )
			++field;
		if( field == UNITMOD_COUNT )
		{
			DEBUG_LOG(( "[LINE: %d in '%s'] UnitModifier has no field '%s'\n", ini->getLineNum(), ini->getFilename().str(), token ));
			throw INI_INVALID_DATA;
		}
		const Int change = scanPercentHundredths( colon + 1 );
		if( change < UNITMOD_LEAST )
			throw INI_INVALID_DATA;
		line.m_modifier.m_change[ field ] = change;
	}
	self->m_unitModifiers.push_back( line );
}

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
static Bool unitModifierLineHits( const UnitModifierLine &line, UpgradeType type, const ThingTemplate *thing )
{
	if( line.m_targets.empty() )
		return type == UPGRADE_TYPE_OBJECT;
	return std::binary_search( line.m_targetIDs.begin(), line.m_targetIDs.end(), thing->getTemplateID() );
}

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
Bool UpgradeTemplate::modifiesUnit( const ThingTemplate *thing ) const
{
	for( size_t i = 0; i < m_unitModifiers.size(); ++i )
		if( unitModifierLineHits( m_unitModifiers[ i ], m_type, thing ) )
			return TRUE;
	return FALSE;
}

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
void UpgradeTemplate::addUnitModifiers( const ThingTemplate *thing, UnitModifier *total ) const
{
	for( size_t i = 0; i < m_unitModifiers.size(); ++i )
		if( unitModifierLineHits( m_unitModifiers[ i ], m_type, thing ) )
			for( Int f = 0; f < UNITMOD_COUNT; ++f )
				total->m_change[ f ] += m_unitModifiers[ i ].m_modifier.m_change[ f ];
}

//-------------------------------------------------------------------------------------------------
/** NW: the templates the UnitModifier lines name, and the upgrade RequiresUpgrade names.  A target stands for
	* its BuildVariations too: a Technical is made from one of its three chassis, never from the name its
	* button has. */
//-------------------------------------------------------------------------------------------------
void UpgradeTemplate::friend_resolveLinks( void )
{
	m_requiredUpgrade = NULL;
	if( m_requiredUpgradeName.isNotEmpty() && m_requiredUpgradeName.compareNoCase( "None" ) != 0 )
	{
		m_requiredUpgrade = TheUpgradeCenter->findUpgrade( m_requiredUpgradeName );
		if( m_requiredUpgrade == NULL )
			DEBUG_LOG(( "Upgrade %s requires '%s', which is no upgrade; it is open without it\n", m_name.str(), m_requiredUpgradeName.str() ));
	}

	for( size_t i = 0; i < m_unitModifiers.size(); ++i )
	{
		UnitModifierLine &line = m_unitModifiers[ i ];
		line.m_targetIDs.clear();
		for( size_t t = 0; t < line.m_targets.size(); ++t )
		{
			const char *name = line.m_targets[ t ].str();
			const size_t length = strlen( name );
			const Bool prefix = length > 0 && name[ length - 1 ] == '*';
			Bool found = FALSE;
			for( const ThingTemplate *thing = TheThingFactory->firstTemplate(); thing; thing = thing->friend_getNextTemplate() )
			{
				if( prefix ? strncmp( thing->getName().str(), name, length - 1 ) != 0 : strcmp( thing->getName().str(), name ) != 0 )
					continue;
				found = TRUE;
				line.m_targetIDs.push_back( thing->getTemplateID() );
				const std::vector<AsciiString> &variations = ( (const ThingTemplate *)thing->getFinalOverride() )->getBuildVariations();
				for( size_t v = 0; v < variations.size(); ++v )
				{
					const ThingTemplate *variation = TheThingFactory->findTemplate( variations[ v ], FALSE );
					if( variation != NULL )
						line.m_targetIDs.push_back( variation->getTemplateID() );
				}
				if( !prefix )
					break;
			}
			if( !found )
				DEBUG_LOG(( "Upgrade %s: UnitModifier target '%s' names no object\n", m_name.str(), name ));
		}
		std::sort( line.m_targetIDs.begin(), line.m_targetIDs.end() );
		line.m_targetIDs.erase( std::unique( line.m_targetIDs.begin(), line.m_targetIDs.end() ), line.m_targetIDs.end() );
	}
}

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
static AsciiString getVetUpgradeName(VeterancyLevel v)
{
	AsciiString tmp;
	tmp = "Upgrade_Veterancy_";
	tmp.concat(TheVeterancyNames[v]);
	return tmp;
}

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
void UpgradeTemplate::friend_makeVeterancyUpgrade(VeterancyLevel v)
{
	m_type = UPGRADE_TYPE_OBJECT;	// veterancy "upgrades" are always per-object, not per-player
	m_name = getVetUpgradeName(v);
	// m_nameKey stays the mask bit newUpgrade gave it
	m_displayNameLabel.clear();	// should never be displayed
	m_buildTime = 0.0f;
	m_cost = 0.0f;
	// leave this alone.
	//m_upgradeMask = ???;
}

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
void UpgradeTemplate::cacheButtonImage()
{
	if( m_buttonImageName.isNotEmpty() )
	{
		m_buttonImage = TheMappedImageCollection->findImageByName( m_buttonImageName );
		DEBUG_ASSERTCRASH( m_buttonImage, ("UpgradeTemplate: %s is looking for button image %s but can't find it. Skipping...", m_name.str(), m_buttonImageName.str() ) );
		m_buttonImageName.clear();	// we're done with this, so nuke it
	}
}


///////////////////////////////////////////////////////////////////////////////////////////////////
// UPGRADE CENTER /////////////////////////////////////////////////////////////////////////////////
///////////////////////////////////////////////////////////////////////////////////////////////////

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
UpgradeCenter::UpgradeCenter( void )
{

	m_upgradeList = NULL;
	m_nextTemplateMaskBit = 0;
	buttonImagesCached = FALSE;
	m_maskBitBeforeMapOverrides = -1;

}  // end UpgradeCenter

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
UpgradeCenter::~UpgradeCenter( void )
{
	for( size_t i = 0; i < m_beforeMapOverrides.size(); ++i )
		m_beforeMapOverrides[ i ].second->deleteInstance();

	// delete all the upgrades loaded from the INI database
	UpgradeTemplate *next;
	while( m_upgradeList )
	{

		// get next
		next = m_upgradeList->friend_getNext();

		// delete head of list
		m_upgradeList->deleteInstance();

		// set head to next element
		m_upgradeList = next;

	}  // end while

}  // end ~UpgradeCenter

//-------------------------------------------------------------------------------------------------
/** Upgrade center initialization */
//-------------------------------------------------------------------------------------------------
void UpgradeCenter::init( void )
{
	UpgradeTemplate* up;
	
	// name will be overridden by friend_makeVeterancyUpgrade

// no, there ISN'T an upgrade for this one...
//up = newUpgrade("");
//up->friend_makeVeterancyUpgrade(LEVEL_REGULAR);

	up = newUpgrade("");
	up->friend_makeVeterancyUpgrade(LEVEL_VETERAN);

	up = newUpgrade("");
	up->friend_makeVeterancyUpgrade(LEVEL_ELITE);

	up = newUpgrade("");
	up->friend_makeVeterancyUpgrade(LEVEL_HEROIC);

}

//-------------------------------------------------------------------------------------------------
/** Upgrade center system reset */
//-------------------------------------------------------------------------------------------------
void UpgradeCenter::reset( void )
{
	// NW: these point at what is about to go; the next match works them out again (resolveLinks)
	m_modifierUpgrades.clear();
	m_salvageUpgrades.clear();

	/* What a map.ini changed goes back, or the next match in this process researches at that price
		 and speed while a machine that never loaded the map does not.  Links stay as they are now: an
		 upgrade the map.ini added may have been linked in beside one it changed. */
	for( Int i = (Int)m_beforeMapOverrides.size() - 1; i >= 0; --i )
	{
		UpgradeTemplate *live = m_beforeMapOverrides[ i ].first;
		UpgradeTemplate *before = m_beforeMapOverrides[ i ].second;
		UpgradeTemplate *next = live->friend_getNext();
		UpgradeTemplate *prev = live->friend_getPrev();
		*live = *before;
		live->friend_setNext( next );
		live->friend_setPrev( prev );
		before->deleteInstance();
	}
	m_beforeMapOverrides.clear();

	/* And what it added goes, with its mask bits.  Left in, the next match that loads a map.ini adding
		 upgrades hands them other bits than a machine that never played the first map; the command
		 buttons and objects that named them were overrides, and those are gone by now. */
	for( size_t i = 0; i < m_addedByMap.size(); ++i )
	{
		unlinkUpgrade( m_addedByMap[ i ] );
		m_addedByMap[ i ]->deleteInstance();
	}
	m_addedByMap.clear();
	if( m_maskBitBeforeMapOverrides >= 0 )
		m_nextTemplateMaskBit = m_maskBitBeforeMapOverrides;
	m_maskBitBeforeMapOverrides = -1;

	if( TheMappedImageCollection && !buttonImagesCached )
	{
		UpgradeTemplate *upgrade;
		for( upgrade = m_upgradeList; upgrade; upgrade = upgrade->friend_getNext() )
		{
			upgrade->cacheButtonImage();
		}
		buttonImagesCached = TRUE;
	}
}

//-------------------------------------------------------------------------------------------------
/** Find upgrade matching name key */
//-------------------------------------------------------------------------------------------------
const UpgradeTemplate *UpgradeCenter::findVeterancyUpgrade( VeterancyLevel level ) const
{
	AsciiString tmp = getVetUpgradeName(level);
	return findUpgrade(tmp);
}

// ------------------------------------------------------------------------------------------------
/** Return the first upgrade template */
// ------------------------------------------------------------------------------------------------
UpgradeTemplate *UpgradeCenter::firstUpgradeTemplate( void )
{
	
	return m_upgradeList;

}  // end firstUpgradeTemplate

//-------------------------------------------------------------------------------------------------
/** Find upgrade matching getUpgradeNameKey(): its mask bit plus one, the same number on every
	* machine, so a network or replay message can carry it */
//-------------------------------------------------------------------------------------------------
const UpgradeTemplate *UpgradeCenter::findUpgradeByKey( NameKeyType key ) const
{
	const UpgradeTemplate *upgrade;

	// search list
	for( upgrade = m_upgradeList; upgrade; upgrade = upgrade->friend_getNext() )
		if( upgrade->getUpgradeNameKey() == key )
			return upgrade;

	NameKeyType retailKey;
	if( TheModNamespace.findRetailKey( key, MODNAME_UPGRADE, &retailKey ) )
		return findUpgradeByKey( retailKey );
	// item not found
	return NULL;
}

//-------------------------------------------------------------------------------------------------
/** Find upgrade matching name */
//-------------------------------------------------------------------------------------------------
const UpgradeTemplate *UpgradeCenter::findUpgrade( const AsciiString& name ) const
{
	// by the name itself, case and all as nameToKey compared it, and without minting a key for a
	// name that is no upgrade
	for( const UpgradeTemplate *upgrade = m_upgradeList; upgrade; upgrade = upgrade->friend_getNext() )
		if( upgrade->getUpgradeName() == name )
			return upgrade;

	return NULL;

}  // end findUpgrade

//-------------------------------------------------------------------------------------------------
/** Allocate a new upgrade template */
//-------------------------------------------------------------------------------------------------
UpgradeTemplate *UpgradeCenter::newUpgrade( const AsciiString& name )
{
	// every upgrade is one bit of UpgradeMaskType; -modfactions puts every mod's beside retail's
	if( m_nextTemplateMaskBit >= UPGRADE_MAX_COUNT )
	{
		DEBUG_LOG(( "Upgrade %s would be upgrade number %d, and UPGRADE_MAX_COUNT is %d\n", name.str(), m_nextTemplateMaskBit + 1, UPGRADE_MAX_COUNT ));
		throw INI_INVALID_DATA;
	}
	UpgradeTemplate *newUpgrade = newInstance(UpgradeTemplate);

	// copy data from the default upgrade
	const UpgradeTemplate *defaultUpgrade = findUpgrade( "DefaultUpgrade" );
	if( defaultUpgrade )
		*newUpgrade = *defaultUpgrade;

	// assign name and starting data
	newUpgrade->setUpgradeName( name );
	newUpgrade->setUpgradeNameKey( (NameKeyType)( m_nextTemplateMaskBit + 1 ) );	// see getUpgradeNameKey

	// Make a unique bitmask for this new template by keeping track of what bits have been assigned
	// damn MSFT! proper ANSI syntax for a proper 64-bit constant is "1LL", but MSVC doesn't recognize it
	UpgradeMaskType newMask;
	newMask.set( m_nextTemplateMaskBit );
	//Int64 newMask = 1i64 << m_nextTemplateMaskBit;
	m_nextTemplateMaskBit++;
	newUpgrade->friend_setUpgradeMask( newMask );

	// link upgrade
	linkUpgrade( newUpgrade );

	// return new upgrade
	return newUpgrade;

}  // end newUnlinkedUpgrade

//-------------------------------------------------------------------------------------------------
/** Link an upgrade to our list */
//-------------------------------------------------------------------------------------------------
void UpgradeCenter::linkUpgrade( UpgradeTemplate *upgrade )
{

	// sanity
	if( upgrade == NULL )
		return;

	// link
	upgrade->friend_setPrev( NULL );
	upgrade->friend_setNext( m_upgradeList );
	if( m_upgradeList )
		m_upgradeList->friend_setPrev( upgrade );
	m_upgradeList = upgrade;

}  // end linkUpgrade

//-------------------------------------------------------------------------------------------------
/** Unlink an upgrade from our list */
//-------------------------------------------------------------------------------------------------
void UpgradeCenter::unlinkUpgrade( UpgradeTemplate *upgrade )
{

	// sanity
	if( upgrade == NULL )
		return;

	if( upgrade->friend_getNext() )
		upgrade->friend_getNext()->friend_setPrev( upgrade->friend_getPrev() );
	if( upgrade->friend_getPrev() )
		upgrade->friend_getPrev()->friend_setNext( upgrade->friend_getNext() );
	else
		m_upgradeList = upgrade->friend_getNext();

}  // end unlinkUpgrade

//-------------------------------------------------------------------------------------------------
/** NW: whether this game's data prices anything in research points.  Without it their readout stays off. */
//-------------------------------------------------------------------------------------------------
Bool UpgradeCenter::usesResearchPoints( void ) const
{
	for( const UpgradeTemplate *upgrade = m_upgradeList; upgrade; upgrade = upgrade->friend_getNext() )
		if( upgrade->getResearchCost() > 0 )
			return TRUE;
	return FALSE;
}

//-------------------------------------------------------------------------------------------------
/** NW: every name an upgrade's unit modifiers and tiers hold turned into what it names.  Once a match, after
	* its map.ini and before its first object: an upgrade may name an object or an upgrade defined later. */
//-------------------------------------------------------------------------------------------------
void UpgradeCenter::resolveLinks( void )
{
	m_modifierUpgrades.clear();
	m_salvageUpgrades.clear();
	std::vector< const UpgradeTemplate * > groups;		// one of each modifier group, its place the group's number
	for( UpgradeTemplate *upgrade = m_upgradeList; upgrade; upgrade = upgrade->friend_getNext() )
	{
		upgrade->friend_resolveLinks();
		upgrade->friend_setModifierGroupID( -1 );
		if( upgrade->getSalvageLevel() > 0 )
			m_salvageUpgrades.push_back( upgrade );
		if( !upgrade->hasUnitModifiers() )
			continue;
		m_modifierUpgrades.push_back( upgrade );
		if( upgrade->friend_getModifierGroup().isEmpty() )
			continue;
		size_t g = 0;
		while( g < groups.size() && groups[ g ]->friend_getModifierGroup().compareNoCase( upgrade->friend_getModifierGroup() ) != 0 )
			++g;
		if( g == groups.size() )
			groups.push_back( upgrade );
		upgrade->friend_setModifierGroupID( (Int)g );
	}
}

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
Bool UpgradeCenter::findUnitModifier( const ThingTemplate *thing, const UpgradeMaskType &playerMask, const UpgradeMaskType *objectMask,
																			UnitModifier *total ) const
{
	total->clear();
	if( thing == NULL || m_modifierUpgrades.empty() )
		return FALSE;

	std::vector< const UpgradeTemplate * > owned;
	for( size_t i = 0; i < m_modifierUpgrades.size(); ++i )
	{
		const UpgradeTemplate *upgrade = m_modifierUpgrades[ i ];
		const Int bit = upgrade->getMaskBit();
		if( ( playerMask.test( bit ) || ( objectMask != NULL && objectMask->test( bit ) ) ) && upgrade->modifiesUnit( thing ) )
			owned.push_back( upgrade );
	}

	for( size_t i = 0; i < owned.size(); ++i )
	{
		// of a group's tiers the highest speaks for all of them: its figures are the whole change so far
		Bool outranked = FALSE;
		for( size_t j = 0; j < owned.size() && owned[ i ]->getModifierGroupID() >= 0 && !outranked; ++j )
			outranked = owned[ j ]->getModifierGroupID() == owned[ i ]->getModifierGroupID() && owned[ j ]->getModifierLevel() > owned[ i ]->getModifierLevel();
		if( !outranked )
			owned[ i ]->addUnitModifiers( thing, total );
	}
	for( Int f = 0; f < UNITMOD_COUNT; ++f )
		total->m_change[ f ] = max( total->m_change[ f ], UNITMOD_LEAST );
	return total->any();
}

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
Bool UpgradeCenter::isUnlocked( const Player *player, const Object *object, const UpgradeTemplate *upgradeTemplate ) const
{
	const UpgradeTemplate *required = upgradeTemplate ? upgradeTemplate->getRequiredUpgrade() : NULL;
	if( required == NULL )
		return TRUE;
	if( player != NULL && player->hasUpgradeComplete( required ) )
		return TRUE;
	if( required->getUpgradeType() == UPGRADE_TYPE_OBJECT )
		return object == NULL || object->hasUpgrade( required );
	return FALSE;
}

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
Int UpgradeCenter::getSalvageLimit( const Player *player ) const
{
	if( m_salvageUpgrades.empty() )
		return SalvageLevelRange.hi;
	Int level = 0;
	for( size_t i = 0; i < m_salvageUpgrades.size() && player != NULL; ++i )
		if( m_salvageUpgrades[ i ]->getSalvageLevel() > level && player->hasUpgradeComplete( m_salvageUpgrades[ i ] ) )
			level = m_salvageUpgrades[ i ]->getSalvageLevel();
	return level;
}

//-------------------------------------------------------------------------------------------------
/** does this player have all the necessary things to make this upgrade */
//-------------------------------------------------------------------------------------------------
Bool UpgradeCenter::canAffordUpgrade( Player *player, const UpgradeTemplate *upgradeTemplate, Bool displayReason ) const
{
 
	// sanity
	if( player == NULL || upgradeTemplate == NULL )
		return FALSE;

	// Pro Rules: a banned upgrade is off the table whatever it costs.  The command bar, the queue and
	// the computer player's build list all ask here before they buy
	if( TheGameLogic->isProRules() && ProRulesBanUpgrade( upgradeTemplate->getUpgradeName() ) )
		return FALSE;

	// NW: a tier whose tier before is not bought; one on an object is asked where the object is known
	if( !isUnlocked( player, NULL, upgradeTemplate ) )
		return FALSE;

	// NW: the research points, for an upgrade priced in them
	if( player->getResearchPoints() < upgradeTemplate->getResearchCost() )
	{
		if( displayReason )
			TheInGameUI->message( "GUI:NotEnoughResearchToUpgrade" );
		return FALSE;
	}

	// money check
	Money *money = player->getMoney();
	if( money->countMoney() < upgradeTemplate->calcCostToBuild( player ) )
	{
		//Post reason why we can't make upgrade!
		if( displayReason )
		{
			TheInGameUI->message( "GUI:NotEnoughMoneyToUpgrade" );
		}
		return FALSE;
	}

	/// @todo maybe have prereq checks for upgrades???

	return TRUE;  // all is well

}  // end canAffordUpgrade

//-------------------------------------------------------------------------------------------------
/** generate a list of upgrade names for WorldBuilder */
//-------------------------------------------------------------------------------------------------
std::vector<AsciiString> UpgradeCenter::getUpgradeNames( void ) const
{
	std::vector<AsciiString> upgradeNames;

	for( UpgradeTemplate *upgrade = m_upgradeList; upgrade; upgrade = upgrade->friend_getNext() )
		upgradeNames.push_back(upgrade->getUpgradeName());

	return upgradeNames;

}  // end getUpgradeNames

//-------------------------------------------------------------------------------------------------
/** Parse an upgrade definition */
//-------------------------------------------------------------------------------------------------
void UpgradeCenter::parseUpgradeDefinition( INI *ini )
{
	// read the name
	const char* c = ini->getNextToken();
	AsciiString name = c;	

	// find existing item if present
	UpgradeTemplate* upgrade = const_cast<UpgradeTemplate*>( TheUpgradeCenter->findUpgrade( name ) );
	if( upgrade == NULL )
	{

		// allocate a new item
		if( ini->getLoadType() == INI_LOAD_CREATE_OVERRIDES && TheUpgradeCenter->m_maskBitBeforeMapOverrides < 0 )
			TheUpgradeCenter->m_maskBitBeforeMapOverrides = TheUpgradeCenter->m_nextTemplateMaskBit;
		upgrade = TheUpgradeCenter->newUpgrade( name );
		if( ini->getLoadType() == INI_LOAD_CREATE_OVERRIDES )
			TheUpgradeCenter->m_addedByMap.push_back( upgrade );

	}  // end if
	else if( ini->getLoadType() == INI_LOAD_CREATE_OVERRIDES )
	{
		UpgradeTemplate *before = newInstance(UpgradeTemplate);
		*before = *upgrade;
		TheUpgradeCenter->m_beforeMapOverrides.push_back( std::make_pair( upgrade, before ) );
	}

	// sanity
	DEBUG_ASSERTCRASH( upgrade, ("parseUpgradeDefinition: Unable to allocate upgrade '%s'\n", name.str()) );

	// parse the ini definition
	upgrade->friend_beginBlock();		// NW: a later block's UnitModifier lines replace an earlier one's
	ini->initFromINI( upgrade, upgrade->getFieldParse() );

}

